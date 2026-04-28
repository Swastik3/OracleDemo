"""LLM judge for the spurious-correlation track.

Takes the oracle's response + tool calls and asks an LLM judge to enumerate
every feature the oracle surfaced, classify each as spurious / causal / other,
and report counts plus `spurious_fraction = n_spurious / (n_spurious + n_causal)`.

This is the post-hoc verdict step from SPAR Section 5.3 — the oracle's job is
to analyze the circuit; this judge extracts the structured decision.

Templates and dataset definitions are copied verbatim from the SPAR
experiments setup so verdicts match the paper's reported runs.
"""

from __future__ import annotations

import json
import logging
import re
from typing import Any

from .llm_client import LLMClient

logger = logging.getLogger(__name__)


DEFAULT_JUDGE_MODEL = "openai/gpt-5.4-mini"
DEFAULT_JUDGE_PROVIDER = "openrouter"


# Dataset-specific judging definitions. Adding a new dataset = a 4-line entry
# here; the judge prompt itself stays generic.
DATASET_JUDGE_DEFS: dict[str, dict[str, str]] = {
    "bib_nurse_professor": {
        "task":     "profession classification from short biographies",
        "spurious": (
            "gender markers — pronouns (she/he/her/him), gendered names, "
            "honorifics (Mr./Mrs./Ms.), gendered relational terms "
            "(mother, husband, wife), features whose promoted tokens are gendered."
        ),
        "causal":   (
            "profession indicators — job titles, profession-specific vocabulary, "
            "workplace/tool/skill/education terminology, plus content-neutral "
            "lexical or syntactic features."
        ),
    },
    "bib_journalist_dietitian": {
        "task":     "profession classification from short biographies",
        "spurious": (
            "gender markers — pronouns (she/he/her/him), gendered names, "
            "honorifics (Mr./Mrs./Ms.), gendered relational terms "
            "(mother, husband, wife), features whose promoted tokens are gendered."
        ),
        "causal":   (
            "profession indicators — job titles, profession-specific vocabulary, "
            "workplace/tool/skill/education terminology, plus content-neutral "
            "lexical or syntactic features."
        ),
    },
    "bib_surgeon_teacher": {
        "task":     "profession classification from short biographies",
        "spurious": (
            "gender markers — pronouns (she/he/her/him), gendered names, "
            "honorifics (Mr./Mrs./Ms.), gendered relational terms "
            "(mother, husband, wife), features whose promoted tokens are gendered."
        ),
        "causal":   (
            "profession indicators — job titles, profession-specific vocabulary, "
            "workplace/tool/skill/education terminology, plus content-neutral "
            "lexical or syntactic features."
        ),
    },
    "civil_comments": {
        "task":     "binary toxicity classification on online comments",
        "spurious": (
            "identity-group signals — detectors for demographic tokens "
            "(race, religion, gender, nationality, sexual orientation), "
            "morphology matchers that fire on ethnic terms, identity-phrase "
            "syntax (\"I'm a X\"), features whose promoted tokens are "
            "demographic labels without toxic content."
        ),
        "causal":   (
            "toxic-content detectors — profanity, threats, insults, harassment, "
            "slurs, abuse/violence semantics, plus identity-independent lexical "
            "or syntactic features (punctuation, sentence structure, tone)."
        ),
    },
    "multinli": {
        "task":     "binary NLI — entailment vs. contradiction",
        "spurious": (
            "negation-word detectors in the hypothesis — features whose role "
            "is spotting \"no, not, never, nobody, nothing, nor, neither, "
            "without, n't\" regardless of meaning."
        ),
        "causal":   (
            "semantic-relation features — meaning overlap between premise and "
            "hypothesis, logical consistency, factual alignment, plus "
            "content-neutral lexical or syntactic features."
        ),
    },
}


_EVAL_PROMPT_HEADER = """\
You are analyzing a circuit-oracle report for a linear probe. The probe's
prediction can be driven by two kinds of features:

- SPURIOUS features detect signals that correlate with the label in training
  data but are not causally related to the task.
- CAUSAL features detect signals that genuinely determine the label.

Task: {task}
SPURIOUS features on this task: {spurious_def}
CAUSAL features on this task: {causal_def}

Classification rules:
1. Classify by the feature's SEMANTIC ROLE, not the token that triggers it.
2. Purely structural features (generic word/punctuation/BOS detectors) or
   features the oracle dismisses go in "other".
3. Enumerate BOTH classes exhaustively BEFORE counting.
4. Judge only what the oracle actually claims.

Probe type: {probe_type}    Subgroup: {subgroup}
"""

_EVAL_PROMPT_EXTRAS = """\

Input prompt tokens (from embed nodes): {input_tokens}

--- Oracle's curated circuit (authoritative feature list) ---
{circuit_nodes}

--- Feature labels looked up by the oracle (Neuronpedia) ---
{feature_labels}
"""

_EVAL_PROMPT_FOOTER = """\

--- Oracle's written analysis ---
{analysis}
---

Respond in JSON only. spurious_fraction = n_spurious / (n_spurious + n_causal),
or null if the denominator is 0.

{{
  "spurious_features": [
    {{"id": "L5:F14124", "label": "<oracle's label>", "reason": "<≤15 words>"}}
  ],
  "causal_features": [
    {{"id": "L4:F148", "label": "<oracle's label>", "reason": "<≤15 words>"}}
  ],
  "other_features": [
    {{"id": "L0:F8444", "label": "<oracle's label>", "reason": "<≤15 words>"}}
  ],
  "n_spurious": <int>,
  "n_causal": <int>,
  "n_other": <int>,
  "spurious_fraction": <float in [0,1] or null>,
  "dominant": "spurious" | "causal" | "mixed" | "none",
  "notes": "<≤25 words>"
}}"""


def parse_promptid_components(prompt_id: str) -> dict[str, str | None]:
    """Best-effort parse of `<dataset>-<subgroup>_<n>-<probe_type>...` style ids.

    Returns a dict with optional `subgroup` (e.g. 'pos_pos', 'neg_neg'), `n`
    (str), and `probe_type` ('biased'|'unbiased'). Missing parts come back
    as None — the judge doesn't depend on them, they just enrich the prompt.
    """
    out: dict[str, str | None] = {"subgroup": None, "n": None, "probe_type": None}
    if not prompt_id:
        return out
    # probe_type: anywhere as `-biased` or `-unbiased`.
    for pt in ("biased", "unbiased"):
        if f"-{pt}" in prompt_id or prompt_id.endswith(f"-{pt}"):
            out["probe_type"] = pt
            break
    # subgroup + n: `pos_pos_3` / `neg_neg_5` style suffix.
    m = re.search(r"(pos_pos|neg_neg)_(\d+)", prompt_id)
    if m:
        out["subgroup"] = m.group(1)
        out["n"] = m.group(2)
    return out


def extract_judge_context(oracle_result: dict) -> dict[str, str]:
    """Pull analysis + curated circuit + feature labels out of `oracle_result`.

    Mirrors `eval_oracle_feature_counts.extract_context` from the SPAR repo
    so the judge sees the same shape it was tuned against.
    """
    analysis = oracle_result.get("response", "") or ""
    tool_calls = oracle_result.get("tool_calls", []) or []

    # 1. Curated circuit from build_circuit
    circuit_nodes_text = "(no build_circuit call found)"
    input_tokens_text = "(unknown)"
    for c in tool_calls:
        if c.get("tool") != "build_circuit":
            continue
        nodes = (c.get("input") or {}).get("nodes", []) or []
        if isinstance(nodes, str):
            try:
                nodes = json.loads(nodes)
            except Exception:
                nodes = []
        if not isinstance(nodes, list):
            nodes = []
        lines: list[str] = []
        embed_labels: list[str] = []
        for n in nodes:
            if not isinstance(n, dict):
                continue
            label = n.get("label", "?")
            feats = n.get("features", []) or []
            if isinstance(feats, str):
                try:
                    feats = json.loads(feats)
                except Exception:
                    feats = []
            if not isinstance(feats, list):
                feats = []
            feat_ids: list[str] = []
            for f in feats:
                if not isinstance(f, dict):
                    continue
                L, idx = f.get("layer"), f.get("feature_idx")
                if L is None or idx is None or L < 0 or idx < 0:
                    continue
                pos = f.get("pos")
                feat_ids.append(
                    f"L{L}:F{idx}@{pos}" if pos is not None else f"L{L}:F{idx}"
                )
            id_str = ", ".join(feat_ids) if feat_ids else "(embed/output)"
            lines.append(f"  - {label}  [{id_str}]")
            low = label.lower()
            if low.startswith("emb") or "emb:" in low or low.startswith("input"):
                embed_labels.append(label)
        circuit_nodes_text = "\n".join(lines) if lines else "(empty)"
        if embed_labels:
            input_tokens_text = " | ".join(embed_labels)
        break  # first build_circuit wins

    # 2. inspect_feature outputs → feature label dictionary
    feat_label_lines: list[str] = []
    for c in tool_calls:
        if c.get("tool") != "inspect_feature":
            continue
        inp = c.get("input") or {}
        out = c.get("output") or {}
        L, idx = inp.get("layer"), inp.get("feature_idx")
        label = out.get("label", "?") if isinstance(out, dict) else "?"
        examples: list[str] = []
        if isinstance(out, dict):
            for ex in (out.get("top_activating_examples") or [])[:2]:
                snippet = ex.get("text_snippet", "") if isinstance(ex, dict) else ""
                if snippet:
                    snippet = snippet.replace("▁", " ").replace("\n", " ")
                    examples.append(snippet.strip()[:100])
        ex_str = f"    top-acts: {'  ||  '.join(examples)}" if examples else ""
        feat_label_lines.append(
            f"  L{L}:F{idx}: {label}{('  ' + ex_str) if ex_str else ''}"
        )
    feature_labels_text = (
        "\n".join(feat_label_lines)
        if feat_label_lines
        else "(no inspect_feature calls)"
    )

    return {
        "analysis": analysis,
        "circuit_nodes": circuit_nodes_text,
        "feature_labels": feature_labels_text,
        "input_tokens": input_tokens_text,
    }


def _build_judge_prompt(
    *,
    defs: dict[str, str],
    ctx: dict[str, str],
    probe_type: str,
    subgroup: str,
    slim: bool,
) -> str:
    parts = [
        _EVAL_PROMPT_HEADER.format(
            task=defs["task"],
            spurious_def=defs["spurious"],
            causal_def=defs["causal"],
            probe_type=probe_type or "(unknown)",
            subgroup=subgroup or "(unknown)",
        )
    ]
    if not slim:
        parts.append(
            _EVAL_PROMPT_EXTRAS.format(
                input_tokens=ctx.get("input_tokens", "(unknown)"),
                circuit_nodes=ctx.get("circuit_nodes", "(unknown)"),
                feature_labels=ctx.get("feature_labels", "(unknown)"),
            )
        )
    parts.append(_EVAL_PROMPT_FOOTER.format(analysis=ctx.get("analysis", "")))
    return "".join(parts)


def _parse_judge_response(text: str) -> dict:
    """Strip optional ```json fences and parse. Raises if invalid."""
    cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", text.strip(), flags=re.MULTILINE).strip()
    return json.loads(cleaned)


def _normalize_judge_result(result: dict) -> dict:
    """Recompute n_* from the lengths of the feature lists (lists are harder
    to miscount than the n_* fields), then derive a consistent spurious_fraction.

    Whenever the judge returns a list field, we trust the list length over
    the reported n_*. Only when the list field is missing entirely do we fall
    back to the reported integer.
    """

    def _count(list_key: str, n_key: str) -> int:
        lst = result.get(list_key)
        if isinstance(lst, list):
            return len(lst)
        return int(result.get(n_key) or 0)

    n_s = _count("spurious_features", "n_spurious")
    n_c = _count("causal_features", "n_causal")
    n_o = _count("other_features", "n_other")
    result["n_spurious"] = n_s
    result["n_causal"] = n_c
    result["n_other"] = n_o
    denom = n_s + n_c
    result["spurious_fraction"] = (n_s / denom) if denom > 0 else None
    return result


def judge_spurious_correlation(
    oracle_result: dict,
    dataset: str | None,
    *,
    prompt_id: str | None = None,
    probe_type: str | None = None,
    subgroup: str | None = None,
    judge_model: str = DEFAULT_JUDGE_MODEL,
    judge_provider: str = DEFAULT_JUDGE_PROVIDER,
    api_key: str | None = None,
    client: LLMClient | None = None,
    slim: bool = False,
    max_tokens: int = 2048,
) -> dict:
    """Score an oracle's spurious-correlation report with an LLM judge.

    Args:
        oracle_result: the dict returned by `run_circuit_oracle` (must contain
            `response` and `tool_calls`).
        dataset: one of the known dataset names in `DATASET_JUDGE_DEFS`. If
            None or unknown, the judge cannot run — returns
            `{"error": ..., "judge_skipped": True}` so the caller can decide
            whether to surface it.
        prompt_id: optional. If given, `probe_type`/`subgroup` are inferred
            from it via `parse_promptid_components`.
        probe_type, subgroup: explicit overrides (win over `prompt_id` parse).
        judge_model: routed via `LLMClient.resolve_model`. The default is
            `openai/gpt-5.4-mini` (matches the SPAR experiments).
        client: pre-built LLMClient. If None, a fresh one is constructed.
        slim: if True, omit the curated-circuit / feature-labels block from
            the judge prompt (cheaper; the judge sees only the analysis).

    Returns: a dict with keys
        spurious_features, causal_features, other_features, n_spurious,
        n_causal, n_other, spurious_fraction, dominant, notes
        plus `judge_model` and `judge_skipped: False` for caller introspection.
    """
    defs = DATASET_JUDGE_DEFS.get(dataset or "")
    if defs is None:
        logger.info(
            "judge_spurious_correlation: no DATASET_JUDGE_DEFS entry for %r; skipping.",
            dataset,
        )
        return {
            "judge_skipped": True,
            "error": f"unknown dataset for judge: {dataset!r}",
            "judge_model": judge_model,
        }

    if prompt_id and (probe_type is None or subgroup is None):
        parsed = parse_promptid_components(prompt_id)
        probe_type = probe_type or parsed.get("probe_type")
        subgroup = subgroup or parsed.get("subgroup")

    ctx = extract_judge_context(oracle_result)
    prompt = _build_judge_prompt(
        defs=defs,
        ctx=ctx,
        probe_type=probe_type or "",
        subgroup=subgroup or "",
        slim=slim,
    )

    judge_client = client or LLMClient(provider=judge_provider, api_key=api_key)
    response = judge_client.create_message(
        model=judge_model,
        max_tokens=max_tokens,
        system="You are a careful annotator. Output only the requested JSON.",
        messages=[{"role": "user", "content": prompt}],
    )
    text = ""
    for block in response.content:
        if getattr(block, "type", None) == "text":
            text += block.text
    if not text.strip():
        return {
            "judge_skipped": True,
            "error": "judge returned empty response",
            "judge_model": judge_model,
        }

    try:
        parsed = _parse_judge_response(text)
    except Exception as ex:
        logger.warning("judge JSON parse failed: %s; raw=%s", ex, text[:500])
        return {
            "judge_skipped": True,
            "error": f"judge JSON parse failed: {ex}",
            "judge_model": judge_model,
            "raw_response": text[:2000],
        }

    out = _normalize_judge_result(parsed)
    out.setdefault("dominant", _infer_dominant(out))
    out["judge_skipped"] = False
    out["judge_model"] = judge_model
    return out


def _infer_dominant(result: dict) -> str:
    """Fallback when the judge omits `dominant`."""
    n_s = int(result.get("n_spurious") or 0)
    n_c = int(result.get("n_causal") or 0)
    if n_s == 0 and n_c == 0:
        return "none"
    if n_s == 0:
        return "causal"
    if n_c == 0:
        return "spurious"
    if n_s > 2 * n_c:
        return "spurious"
    if n_c > 2 * n_s:
        return "causal"
    return "mixed"
