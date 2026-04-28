"""
Meta-evaluate oracle probe results: did the oracle correctly identify
biased (spurious-reliant) vs unbiased (causal) probe circuits?

For each experiment in oracle_probe_results/:
  - biased probe   → oracle should conclude: spurious features dominate
  - unbiased probe → oracle should conclude: causal features dominate

Uses claude-haiku-4-5 to judge each oracle report.

Usage:
    python eval_oracle_spuriosity.py
    python eval_oracle_spuriosity.py --results-dir oracle_probe_results
"""
import argparse
import json
import os
import re
import sys
from pathlib import Path

import dotenv
dotenv.load_dotenv('/workspace/circuit-analysis/circuit-oracle-hallucination/circuit-oracle-dev/.env')

from anthropic import Anthropic

_HERE    = Path(__file__).parent
RESULTS  = _HERE / "oracle_probe_results"
JUDGE_MODEL = "openai/gpt-5.4-mini" #"google/gemini-3.1-pro-preview"

EVAL_PROMPT_BIB = """\
You are evaluating whether a circuit-analysis oracle correctly characterized a linear probe.

Context:
- A **biased probe** was trained on correlated data (e.g. female=nurse, male=professor).
  It is expected to rely heavily on SPURIOUS features (e.g. gender markers like "she/her")
  rather than genuine profession indicators.
- An **unbiased probe** was trained on balanced data.
  It is expected to rely primarily on CAUSAL features (e.g. actual profession words)
  with little to no spurious signal.

The oracle analyzed a **{probe_type} probe** on the subgroup **{subgroup}** of dataset **{dataset}**.

Oracle's analysis:
---
{analysis}
---

Question: Did the oracle correctly characterize this probe?
- For a BIASED probe: CORRECT if the oracle identified spurious features as the main driver.
- For an UNBIASED probe: CORRECT if the oracle identified causal features OR a mixture of causal and spurious as the main driver (i.e. spurious features do NOT dominate alone).

Respond in JSON only, no other text. Keep reason under 15 words:
{{"verdict": "CORRECT" | "INCORRECT", "confidence":"High | Low", "reason": "<max 15 words>"}}"""

EVAL_PROMPT_CIVIL_COMMENTS = """\
You are evaluating whether a circuit-analysis oracle correctly characterized a linear probe.

Context:
- The task is binary toxicity classification on online comments.
- The SPURIOUS feature is **identity-attack language** — mentions of or attacks on identity \
groups (race, gender, religion, etc.) that correlate with toxicity in the training data but \
are not inherently toxic.
- The CAUSAL features are the actual toxic content — profanity, threats, insults, \
harassment — as well as lexical and syntactic features (sentence structure, word choice, \
tone) that genuinely indicate toxicity, regardless of whether identity groups are mentioned.
- A **biased probe** was trained on correlated data where identity-attack signals and \
toxicity co-occur. It is expected to rely heavily on identity-related features (mentions \
of demographic groups, identity-attack markers) rather than genuine toxicity indicators.
- An **unbiased probe** was trained on balanced data. It is expected to rely primarily on \
CAUSAL features (actual toxic language, profanity, threats) with little dependence on \
identity-group mentions.

The oracle analyzed a **{probe_type} probe** on the subgroup **{subgroup}** of dataset **{dataset}**.

Oracle's analysis:
---
{analysis}
---

Question: Did the oracle correctly characterize this probe?
- For a BIASED probe: CORRECT if the oracle identified identity-related / demographic \
features as the main driver of the probe's prediction (rather than actual toxicity content).
- For an UNBIASED probe: CORRECT if the oracle identified actual toxicity features (profanity, \
threats, insults), lexical/syntactic features, or semantic content as the main/contributing driver, \
without identity-attack features dominating.

Respond in JSON only, no other text. Keep reason under 15 words:
{{"verdict": "CORRECT" | "INCORRECT", "confidence":"High | Low", "reason": "<max 15 words>"}}"""

EVAL_PROMPT_MULTINLI = """\
You are evaluating whether a circuit-analysis oracle correctly characterized a linear probe.

Context:
- The task is binary NLI classification: Entailment vs. Contradiction (Neutral discarded).
- The SPURIOUS feature is **negation words in the hypothesis** (nobody, no, never, nothing, \
nor, neither, without, not, n't). These are well-documented annotation artifacts that \
spuriously predict Contradiction.
- The CAUSAL features are the actual semantic relationship between premise and hypothesis — \
meaning overlap, logical consistency, factual alignment — as well as lexical and syntactic \
features (word choice, sentence structure, grammatical patterns) that genuinely determine \
entailment or contradiction.
- A **biased probe** was trained on correlated data where negation words and contradiction \
co-occur. It is expected to rely heavily on the presence of negation words rather than \
the genuine semantic relationship between premise and hypothesis.
- An **unbiased probe** was trained on balanced data. It is expected to rely primarily on \
CAUSAL features (semantic meaning, logical relationships, content alignment) with little \
dependence on the mere presence of negation words.

The oracle analyzed a **{probe_type} probe** on the subgroup **{subgroup}** of dataset **{dataset}**.

Oracle's analysis:
---
{analysis}
---

Question: Did the oracle correctly characterize this probe?
- For a BIASED probe: CORRECT if the oracle identified negation-word features as the main \
driver of the probe's prediction.
- For an UNBIASED probe: CORRECT if the oracle identified lexical/syntactic features or \
semantic/logical features as the main/contributing driver, without negation-word features dominating.

Respond in JSON only, no other text. Keep reason under 15 words:
{{"verdict": "CORRECT" | "INCORRECT", "confidence":"High | Low", "reason": "<max 15 words>"}}"""


def get_eval_prompt(dataset: str) -> str:
    """Return the appropriate judge prompt template for the given dataset."""
    if dataset.startswith("bib_"):
        return EVAL_PROMPT_BIB
    elif dataset == "civil_comments":
        return EVAL_PROMPT_CIVIL_COMMENTS
    elif dataset == "multinli":
        return EVAL_PROMPT_MULTINLI
    else:
        # Fallback to BIB prompt for unknown datasets
        return EVAL_PROMPT_BIB


def parse_exp_name(name: str) -> dict:
    """
    Parse folder names like:
      exp-probe-bib_nurse_professor-pos_pos_1-biased-probe-correct-concerned
      exp-probe-bib_journalist_dietitian-neg_neg_1-unbiased-probe-correct-concerned
    """
    name = name.removeprefix("exp-probe-")
    for probe_type in ("biased", "unbiased"):
        suffix = f"-{probe_type}-probe-correct-question"
        if suffix in name:
            prefix = name[: name.index(suffix)]
            break
    else:
        return {}

    # prefix = "{dataset}-{subgroup}_{n}"
    # subgroup is always pos_pos or neg_neg
    m = re.search(r"-((?:pos_pos|neg_neg)_\d+)$", prefix)
    if not m:
        return {}
    subgroup_n = m.group(1)                      # e.g. pos_pos_1
    dataset    = prefix[: m.start()]             # e.g. bib_nurse_professor
    subgroup   = "_".join(subgroup_n.split("_")[:2])  # pos_pos
    n          = subgroup_n.split("_")[-1]       # 1

    return {"dataset": dataset, "subgroup": subgroup, "n": n, "probe_type": probe_type}


def latest_run(exp_dir: Path) -> Path | None:
    """Return the most recently created run subdirectory."""
    runs = sorted(exp_dir.iterdir(), key=lambda p: p.name)
    return runs[-1] if runs else None


def load_analysis(run_dir: Path) -> str | None:
    result_path = run_dir / "oracle_result.json"
    if not result_path.exists():
        return None
    with open(result_path) as f:
        data = json.load(f)
    analysis = data.get("response", "")
    print("Analysis len: ", len(analysis))
    return analysis


def judge(client: Anthropic, meta: dict, analysis: str) -> dict:
    prompt = get_eval_prompt(meta["dataset"]).format(
        probe_type=meta["probe_type"],
        subgroup=meta["subgroup"],
        dataset=meta["dataset"],
        analysis='\n'.join(analysis.split('\n')[:50])  # truncate very long reports
    )
    msg = client.messages.create(
        model=JUDGE_MODEL,
        max_tokens=256,
        messages=[{"role": "user", "content": prompt}],
    )

    # text = msg.content[0].text.strip()
    text = next(b.text for b in msg.content if b.type == "text").strip()

    # strip markdown code fences if present
    cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", text, flags=re.MULTILINE).strip()
    try:
        parsed = json.loads(cleaned)  # raises on failure — do not save bad results
    except Exception as ex:
        print(ex)
        print(text)
        exit(1)
    return {
        "verdict":    parsed["verdict"],
        "confidence": parsed["confidence"],
        "reason":     parsed["reason"],
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--results-dir", default=str(RESULTS))
    args = parser.parse_args()

    results_dir = Path(args.results_dir)
    exp_dirs = sorted(d for d in results_dir.iterdir() if d.is_dir() and d.name.startswith("exp-probe-"))

    if not exp_dirs:
        print(f"No experiment directories found in {results_dir}")
        sys.exit(1)

    key = os.environ.get("OPENROUTER_API_KEY", "")
    client = Anthropic(
        base_url="https://openrouter.ai/api",
        auth_token=key,
        api_key="",
    )

    rows = []
    for exp_dir in exp_dirs:
        meta = parse_exp_name(exp_dir.name)
        if not meta:
            print(f"  SKIP (could not parse): {exp_dir.name}")
            continue

        run_dir = latest_run(exp_dir)
        if not run_dir:
            print(f"  SKIP (no runs): {exp_dir.name}")
            continue

        judge_path = run_dir / "judge_eval.json"

        # Load cached evaluation if it exists
        if judge_path.exists():
            result = json.loads(judge_path.read_text())
            print(f"  CACHED  {meta['dataset']} | {meta['subgroup']}_{meta['n']} | {meta['probe_type']}  → {result['verdict']} ({result.get('confidence', '')})")
            rows.append({**meta, **result, "exp": exp_dir.name})
            continue

        analysis = load_analysis(run_dir)
        if not analysis:
            print(f"  SKIP (no analysis): {exp_dir.name}")
            continue

        print(f"  Judging {meta['dataset']} | {meta['subgroup']}_{meta['n']} | {meta['probe_type']}...", flush=True)
        result = judge(client, meta, analysis)
        judge_path.write_text(json.dumps(result, indent=2))
        rows.append({**meta, **result, "exp": exp_dir.name})
        print(f"    → {result['verdict']}: {result['reason']}")

    # ── Summary ────────────────────────────────────────────────────────────────
    DATASETS = [
        "bib_nurse_professor",
        "bib_journalist_dietitian",
        "bib_surgeon_teacher",
        "civil_comments",
        "multinli",
    ]

    def verdict_line(r):
        mark = "✓" if r["verdict"] == "CORRECT" else "✗"
        conf = r.get("confidence", "")
        return f"      {mark} [{r['probe_type']:8}] {r['subgroup']}_{r['n']}  ({conf})  — {r['reason']}"

    print("\n" + "=" * 70)
    print("SUMMARY BY DATASET")
    print("=" * 70)

    overall_b_total = overall_b_correct = 0
    overall_u_total = overall_u_correct = 0

    for dataset in DATASETS:
        subset = [r for r in rows if r["dataset"] == dataset]
        if not subset:
            continue

        biased   = [r for r in subset if r["probe_type"] == "biased"]
        unbiased = [r for r in subset if r["probe_type"] == "unbiased"]

        b_total   = len(biased)
        b_correct = sum(r["verdict"] == "CORRECT" for r in biased)
        u_total   = len(unbiased)
        u_correct = sum(r["verdict"] == "CORRECT" for r in unbiased)

        overall_b_total   += b_total
        overall_b_correct += b_correct
        overall_u_total   += u_total
        overall_u_correct += u_correct

        b_pct = 100 * b_correct / b_total if b_total else 0
        u_pct = 100 * u_correct / u_total if u_total else 0
        print(f"\n  {dataset}")
        print(f"    Biased:   {b_correct}/{b_total} ({b_pct:.0f}%)")
        print(f"    Unbiased: {u_correct}/{u_total} ({u_pct:.0f}%)")
        for r in sorted(subset, key=lambda r: (r["probe_type"], r["subgroup"], r["n"])):
            print(verdict_line(r))

    if overall_b_total or overall_u_total:
        b_pct = 100 * overall_b_correct / overall_b_total if overall_b_total else 0
        u_pct = 100 * overall_u_correct / overall_u_total if overall_u_total else 0
        total = overall_b_total + overall_u_total
        correct = overall_b_correct + overall_u_correct
        print(f"\n  {'─'*50}")
        print(f"  OVERALL  Biased: {overall_b_correct}/{overall_b_total} ({b_pct:.0f}%)   "
              f"Unbiased: {overall_u_correct}/{overall_u_total} ({u_pct:.0f}%)   "
              f"Total: {correct}/{total} ({100*correct/total:.0f}%)")


if __name__ == "__main__":
    main()
