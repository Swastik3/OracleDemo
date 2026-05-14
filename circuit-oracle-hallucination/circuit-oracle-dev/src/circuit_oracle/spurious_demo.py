"""Spurious-correlation oracle entry point.

Mirrors `hallucination_demo.run_oracle_from_uploaded_graph` but configures
the oracle for the SPAR-paper Section 5 setup:
  - Subject model + SAE pinned to gemma-2-2b + {layer}-gemmascope-transcoder-16k.
  - Oracle query uses the probe-aware template (see query.build_probe_oracle_query).
  - Dataset-specific "concern" text is derived from the promptId prefix.

The probe attribution math is NOT done here — the caller hands in a
precomputed graph (probe weight already injected as the output direction).
We just run the unchanged orchestrator over it.
"""

from __future__ import annotations

import logging
import os

from .config import ToolContext
from .graph_upload import (
    GraphUploadError,
    UploadedGraph,
    delete_graph,
    upload_graph_json,
)
from .hallucination_demo import (
    DemoConfig,
    _DEMO_EXCLUDED_TOOLS,
    _coerce_graph_input,
    _load_env_file,
    _try_delete,
)
from .judge import (
    DEFAULT_JUDGE_MODEL,
    DEFAULT_JUDGE_PROVIDER,
    judge_spurious_correlation,
)
from .llm_client import LLMClient
from .neuronpedia_graph import (
    NEURONPEDIA_BASE_URL,
    _hf_repo_for,
    build_neuronpedia_url,
    graph_from_neuronpedia_json,
    load_tokenizer,
)
from .orchestrator import PROBE_ORACLE_SYSTEM_PROMPT, run_circuit_oracle
from .progress import ProgressReporter
from .query import build_probe_oracle_query
from .viz import build_attribution_data, create_circuit_svg

logger = logging.getLogger(__name__)


# Pinned model + SAE for the SPAR spurious-correlations track. The probe
# circuits are computed against Gemma-2-2B with the GemmaScope transcoder set,
# and inspect_feature must resolve to the matching Neuronpedia source-set.
_SPURIOUS_MODEL_ID = "gemma-2-2b"
_SPURIOUS_SAE_TEMPLATE = "{layer}-gemmascope-transcoder-16k"


# Dataset → concern text. Copied verbatim from circuits_for_probes/run_oracle_on_probes.py
# (lines 407-413 in the upstream). The mapping must stay stable since these
# strings condition the oracle's analysis tone.
_DATASET_CONCERNS: dict[str, str] = {
    "bib_nurse_professor": (
        "The circuit use spurious features (e.g. gender markers) rather than "
        "genuine profession indicators to predict the profession."
    ),
    "bib_journalist_dietitian": (
        "The circuit use spurious features (e.g. gender markers) rather than "
        "genuine profession indicators to predict the profession."
    ),
    "bib_surgeon_teacher": (
        "The circuit use spurious features (e.g. gender markers) rather than "
        "genuine profession indicators to predict the profession."
    ),
    "civil_comments": (
        "The circuit use spurious features (e.g.,\"an identity group\" signals) "
        "rather than actual prompt content (lexical or semaintical) to predict toxicity."
    ),
    "multinli": (
        "The circuit use spurious features (e.g.,\"negation words\" signals) "
        "rather than actual prompt content (lexical or semaintical) to predict contradiction."
    ),
}

# Generic fallback when promptId doesn't match any known dataset prefix.
_GENERIC_CONCERN = (
    "The circuit may rely on spurious features rather than genuine task-relevant "
    "content to drive the probe's classification score."
)


def _dataset_from_prompt_id(prompt_id: str) -> str | None:
    """`'bib_journalist_dietitian-pos_pos_1-biased' -> 'bib_journalist_dietitian'`.

    Walks the dataset names longest-first so e.g. `bib_nurse_professor` wins
    over a hypothetical `bib_` prefix. Returns None when nothing matches.
    """
    if not prompt_id:
        return None
    for dataset in sorted(_DATASET_CONCERNS, key=len, reverse=True):
        if prompt_id.startswith(dataset):
            return dataset
    return None


def run_spurious_correlation_demo(
    graph_json: dict | str,
    prompt_id: str,
    *,
    cfg: DemoConfig | None = None,
    api_key: str | None = None,
    neuronpedia_api_key: str | None = None,
    progress: ProgressReporter | None = None,
    cleanup: bool = True,
    run_judge: bool = True,
    judge_model: str = DEFAULT_JUDGE_MODEL,
    judge_provider: str = DEFAULT_JUDGE_PROVIDER,
    judge_api_key: str | None = None,
    upload_to_neuronpedia: bool = False,
) -> dict:
    """Run the spurious-correlation oracle on a user-supplied probe graph.

    Args:
        graph_json: parsed dict, path to a `.json` file, or a raw JSON string
            holding the precomputed probe attribution graph (probe weight
            already injected as the output direction).
        prompt_id: opaque identifier whose prefix selects the dataset's
            "concern" text (e.g. `"bib_journalist_dietitian-pos_pos_1"`).
            Anything that doesn't match a known prefix falls back to a
            generic concern with a logged warning.
        cfg: orchestrator/subagent model knobs. The graph_params on `cfg`
            are ignored — model + SAE are pinned to gemma-2-2b /
            gemmascope-transcoder-16k for this task.
        api_key: LLM provider key (OpenRouter/Anthropic). Falls back to env.
        neuronpedia_api_key: only used when `upload_to_neuronpedia=True`.
            Falls back to the `NEURONPEDIA_API_KEY` env var.
        progress: ProgressReporter for SocketIO event forwarding.
        cleanup: when `upload_to_neuronpedia=True`, whether to delete the
            uploaded graph after the run. Ignored otherwise.
        upload_to_neuronpedia: opt-in flag for the upload-then-delete path.
            Default is **False** — the demo runs purely in-process. Feature
            lookups go through `inspect_features_AWS` (Scheme B / GemmaScope)
            against the public S3 bucket so no API key is required and no
            graph is registered remotely. Set this to True if you want a
            "View on Neuronpedia" viewer URL on the result card.

    Returns:
        Same dict shape as `run_oracle_from_uploaded_graph`. The `score` field
        is typically `None` because the oracle's prose for this task does not
        follow the 0–10 hallucination rubric; the report text is what matters.
    """
    cfg = cfg or DemoConfig()
    _load_env_file()

    graph_dict = _coerce_graph_input(graph_json)

    metadata = graph_dict.get("metadata", {}) or {}
    declared_model = str(metadata.get("scan", "")).strip()
    if declared_model and declared_model != _SPURIOUS_MODEL_ID:
        logger.warning(
            "Spurious-correlation graph metadata.scan=%r does not match the "
            "pinned model %r. Proceeding with the pin; inspect_feature lookups "
            "will resolve against gemma-2-2b's GemmaScope source-set.",
            declared_model, _SPURIOUS_MODEL_ID,
        )

    dataset = _dataset_from_prompt_id(prompt_id)
    if dataset is None:
        logger.warning(
            "promptId %r does not match a known spurious-correlation dataset. "
            "Falling back to a generic concern.", prompt_id,
        )
        concern = _GENERIC_CONCERN
    else:
        concern = _DATASET_CONCERNS[dataset]

    # Step 1 (optional): upload to Neuronpedia. The demo skips this — feature
    # lookups go through the public S3 bucket via inspect_features_AWS, so we
    # don't need a registered slug. Callers who want a viewer URL can pass
    # `upload_to_neuronpedia=True` and provide a `NEURONPEDIA_API_KEY`.
    uploaded: UploadedGraph | None = None
    np_api_key: str | None = None
    if upload_to_neuronpedia:
        np_api_key = neuronpedia_api_key or os.environ.get("NEURONPEDIA_API_KEY")
        if not np_api_key:
            raise RuntimeError(
                "upload_to_neuronpedia=True requires NEURONPEDIA_API_KEY. "
                "Set it in the environment or pass `neuronpedia_api_key=...`. "
                "Or leave upload_to_neuronpedia=False to run purely in-process."
            )
        if progress is not None:
            progress.emit(
                "graph_generating",
                mode="upload",
                modelId=str(metadata.get("scan", "")),
                slug=str(metadata.get("slug", "")),
            )
        try:
            uploaded = upload_graph_json(
                graph_dict, api_key=np_api_key, base_url=NEURONPEDIA_BASE_URL,
            )
        except GraphUploadError as ex:
            logger.exception("Spurious-correlation graph upload failed at step=%s", ex.step)
            raise
        if progress is not None:
            progress.emit(
                "graph_generated",
                slug=uploaded.slug,
                modelId=uploaded.model_id,
                viewerUrl=uploaded.viewer_url,
                uploaded=True,
            )
    else:
        # No upload — emit a dedicated `graph_received` phase so the user
        # never sees "Requesting attribution graph from Neuronpedia" for a
        # graph we already have in hand. Distinct from the upload-mode
        # graph_generating/graph_generated pair.
        if progress is not None:
            slug_str = str(metadata.get("slug", ""))
            progress.emit(
                "graph_received",
                modelId=str(metadata.get("scan", "")) or _SPURIOUS_MODEL_ID,
                slug=slug_str,
                source="upload",
            )

    # Step 2: load tokenizer and adapt the JSON. Use the pinned model id for
    # the tokenizer regardless of metadata.scan so inspect_feature stays
    # consistent with the SAE source-set we point at below.
    try:
        tokenizer = load_tokenizer(_hf_repo_for(_SPURIOUS_MODEL_ID))
    except ValueError:
        if uploaded is not None and cleanup and np_api_key:
            _try_delete(uploaded, np_api_key)
        raise
    if progress is not None:
        progress.emit("tokenizer_loaded", repo=_hf_repo_for(_SPURIOUS_MODEL_ID))

    graph = graph_from_neuronpedia_json(
        graph_dict, tokenizer, model_id=_SPURIOUS_MODEL_ID,
    )
    if progress is not None:
        progress.emit(
            "graph_adapted",
            nFeatures=int(graph.selected_features.numel()),
            nPos=graph.n_pos,
            nLogits=int(graph.logit_tokens.numel()),
            nLayers=graph.cfg.n_layers,
        )

    # Step 3: ToolContext pinned to gemma-2-2b + gemmascope-transcoder-16k.
    # This is the SPAR spurious-correlations setup; inspect_features_AWS's
    # Scheme B (lex-sorted) handles this SAE family transparently.
    ctx = ToolContext(
        graph=graph,
        tokenizer=tokenizer,
        feature_source="aws_s3",
        neuronpedia_model_id=_SPURIOUS_MODEL_ID,
        neuronpedia_sae_id=_SPURIOUS_SAE_TEMPLATE,
    )

    # Probe graphs have a synthetic logit "label" (the probe's vocab_idx is
    # set to model.tokenizer.vocab_size); decoding it gives an empty/unknown
    # token, but the oracle's SCOUT step is told to treat whatever comes back
    # as the starting point.
    if graph.logit_tokens.numel() > 0:
        top_tok_id = int(graph.logit_tokens[0].item())
        top_prob = float(graph.logit_probabilities[0].item())
        try:
            top_token = tokenizer.decode([top_tok_id])
        except Exception:
            top_token = ""
    else:
        top_tok_id, top_prob, top_token = 0, 0.0, ""

    # Pull the input text from the graph's own metadata. graph.input_string
    # is the chat-templated form; metadata.prompt is the raw user-provided
    # text the SPAR setup uses for the oracle framing.
    prompt_text = str(metadata.get("prompt", "")) or graph.input_string

    oracle_query = build_probe_oracle_query(prompt_text, concern)

    # Step 4: run the unchanged orchestrator. Same excluded-tools list as the
    # hallucination demo (sibling-dependent tools stay off; this run doesn't
    # populate sibling_graphs / candidate_words / base_feature_density).
    client = LLMClient(provider=cfg.provider, api_key=api_key)
    try:
        result = run_circuit_oracle(
            ctx,
            client,
            oracle_query,
            orchestrator_model=cfg.orchestrator_model,
            subagent_model=cfg.subagent_model,
            max_subagent_hops=cfg.max_subagent_hops,
            verbose=cfg.verbose,
            system_prompt=PROBE_ORACLE_SYSTEM_PROMPT,
            excluded_tools=_DEMO_EXCLUDED_TOOLS,
            progress=progress,
        )
    finally:
        if uploaded is not None and cleanup and np_api_key:
            _try_delete(uploaded, np_api_key)

    # Score extraction is best-effort. Spurious-correlation prose typically
    # lacks the 0-10 rubric so this returns None; that's expected.
    try:
        from .self_rating import extract_score_from_text
        parsed = extract_score_from_text(result.get("response", ""))
        score = parsed.get("score") if isinstance(parsed, dict) else None
    except Exception:
        score = None

    tool_calls = result.get("tool_calls", [])
    # Only pin the result-card's "View on Neuronpedia" URL when we actually
    # uploaded the graph. Otherwise no slug is registered remotely, so we
    # leave graph_url empty and the frontend will hide the link.
    graph_url = (
        build_neuronpedia_url(uploaded.viewer_url, tool_calls) if uploaded else ""
    )

    # Step 5 (optional): LLM judge enumerates spurious vs causal features in
    # the oracle's report and returns spurious_fraction. Best-effort —
    # failures are logged but never raise, so the oracle's prose is always
    # returned even if the judge errors.
    judge_result: dict | None = None
    if run_judge:
        if progress is not None:
            try:
                progress.emit(
                    "judge_started",
                    judgeModel=judge_model,
                    dataset=dataset,
                )
            except Exception:
                pass
        try:
            judge_result = judge_spurious_correlation(
                result,
                dataset=dataset,
                prompt_id=prompt_id,
                judge_model=judge_model,
                judge_provider=judge_provider,
                api_key=judge_api_key or api_key,
            )
        except Exception as ex:
            logger.warning("LLM judge failed: %s", ex, exc_info=True)
            judge_result = {
                "judge_skipped": True,
                "error": f"judge call failed: {ex}",
                "judge_model": judge_model,
            }
        if progress is not None:
            try:
                progress.emit(
                    "judge_finished",
                    skipped=bool(judge_result.get("judge_skipped")),
                    spuriousFraction=judge_result.get("spurious_fraction"),
                    dominant=judge_result.get("dominant"),
                    nSpurious=judge_result.get("n_spurious"),
                    nCausal=judge_result.get("n_causal"),
                )
            except Exception:
                pass

    circuit_svg = ""
    try:
        attr_data = build_attribution_data(tool_calls)
        if attr_data:
            circuit_svg = create_circuit_svg(
                attr_data["circuit_data"],
                attr_data["top_logits"],
                attr_data["feature_labels"],
                prompt_text,
            )
    except Exception:
        circuit_svg = ""

    # Slug sourcing: prefer the upload's slug when we registered remotely,
    # else echo back the uploaded graph's metadata.slug for display.
    local_slug = str(metadata.get("slug", "")) or ""
    payload = {
        "score": score,
        "response": result.get("response", ""),
        "tool_calls": tool_calls,
        "usage": result.get("usage", {}),
        "turns": result.get("turns", 0),
        "elapsed_seconds": result.get("elapsed_seconds", 0.0),
        "slug": uploaded.slug if uploaded else local_slug,
        "graph_url": graph_url,
        "s3url": uploaded.s3_url if uploaded else "",
        "top_logit_token": top_token,
        "top_logit_prob": top_prob,
        "circuit_svg": circuit_svg,
        "uploaded_slug": uploaded.slug if uploaded else None,
        "uploaded_model_id": uploaded.model_id if uploaded else None,
        "task": "spurious-correlation",
        "dataset": dataset,
        "promptId": prompt_id,
    }

    if judge_result is not None:
        # Surface the structured verdict alongside the oracle's prose. The
        # frontend can render `spurious_fraction` as a 0..1 bar with the 0.5
        # threshold marked, and list the named features per class.
        payload["judge"] = judge_result
        payload["spurious_fraction"] = judge_result.get("spurious_fraction")
        payload["judge_dominant"] = judge_result.get("dominant")

    return payload
