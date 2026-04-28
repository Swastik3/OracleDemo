# Feature-count judge: defence note

Companion to `eval_oracle_feature_counts.py`. Justifies why the richer,
structured prompt is worth keeping over either (a) the original binary verdict
prompt in `eval_oracle_spuriosity.py` or (b) a slim analysis-only variant.

## Motivation

The binary judge in `eval_oracle_spuriosity.py` collapses each oracle report to
`CORRECT` / `INCORRECT`. Inspection of civil_comments unbiased failures showed
the oracle was often producing **nuanced, dual-pathway analyses** (e.g.
identifying both spurious identity detectors and causal abuse/violence
features) that the binary judge was throwing away. We wanted:

1. A quantitative measure — spurious vs causal feature counts — that
   preserves the nuance.
2. Biased and unbiased probes judged independently (no pairing, no
   confirmation bias about which class "should" dominate).
3. A single generalized prompt that works across all four datasets
   (`bib_nurse_professor`, `bib_journalist_dietitian`, `civil_comments`,
   `multinli`) via a small `DATASET_DEFS` dict rather than per-dataset
   templates.

## Three-way comparison

All numbers judged by the same model (`openai/gpt-5.4-mini`) against the
same 80 oracle runs (4 datasets × 10 prompts × 2 probe types). FULL numbers
reflect the tuned accuracy rule (threshold on `spurious_fraction` + retry on
empty counts — see "Tuning applied" below).

| Variant                                   | Biased      | Unbiased    | Total         |
|-------------------------------------------|------------:|------------:|--------------:|
| Old binary (`eval_oracle_spuriosity.py`)  | 38/40 (95%) | 27/40 (68%) | **65/80 (81%)** |
| New FULL — tuned                          | 37/40 (92%) | 33/40 (82%) | **70/80 (88%)** |
| New FULL — untuned (`dominant`-based)     | 35/40 (88%) | 33/40 (82%) | **68/80 (85%)** |
| New SLIM (analysis only)                  | 30/40 (75%) | 27/40 (68%) | **57/80 (71%)** |

Per dataset (biased / unbiased) under tuned FULL vs old binary vs SLIM:

| Dataset                  | Old      | Full tuned | Slim    |
|--------------------------|----------|------------|---------|
| bib_nurse_professor      | 10 / 10  | 10 / 10    | 8 / 10  |
| bib_journalist_dietitian | 10 / 6   | 10 / 9     | 9 / 9   |
| civil_comments           | 10 / 3   | 10 / 5     | 8 / 2   |
| multinli                 | 8 / 8    | 7 / 9      | 5 / 6   |

## Is the larger prompt earning its tokens?

Yes. FULL beats SLIM by **+13 points biased, +14 points unbiased,
+14 points overall**. SLIM is actually *worse* than the old binary prompt
(71% vs 81%): when the judge is asked to enumerate features without access to
the curated circuit and Neuronpedia labels, it hallucinates features from the
prose and over-classifies as spurious, especially on civil_comments unbiased
(2/10 vs 5/10 FULL) and multinli (both directions).

Prompt size: median ~6.3k chars FULL vs ~4.2k chars SLIM. The extra ~2.1k
chars swing the result by 14 points — strong ROI. The prompt *template* is
already terse; length comes from interpolated `build_circuit` nodes and
`inspect_feature` labels, not instructions.

## FULL (tuned) vs old binary

Tuned FULL trades **−1 biased** for **+6 unbiased** (the failure mode we
cared about in the first place). The remaining 3 biased losses are all
**multinli pos_pos_3 / pos_pos_4 / pos_pos_8** — oracle's analysis genuinely
focused on semantic/lexical features rather than negation (`spurious_fraction`
0.18 / 0.00 / 0.00). FULL correctly reports "spurious does not dominate"; old
binary was lenient and called it CORRECT as long as negation was mentioned
anywhere. These are honest oracle weaknesses, not judge noise.

## Tuning applied

Two local changes, no prompt edit, no API calls except one retry.

### 1. Threshold-based accuracy rule

Replaced `dominant`-based `is_correct` with a symmetric threshold on
`spurious_fraction`:

- biased correct iff `spurious_fraction >= 0.5`
- unbiased correct iff `spurious_fraction <= 0.5`
- `None` (empty counts) → always incorrect

`dominant` was a coarse label the judge computed itself; `spurious_fraction`
is the actual number, and the threshold treats `mixed` (frac = 0.5) as
correct for both probe types — which is the right semantics. Under the old
asymmetric rule, `biased` required `dom == "spurious"` but `unbiased`
accepted `{causal, mixed}`, which was inconsistent.

Rescues: **multinli pos_pos_2 biased** (frac 0.50, was `dom=mixed` → now
correct). Pure code change in the summary section.

### 2. Retry on empty counts

In the cached-row check, if a cached judge result has
`n_spurious + n_causal + n_other == 0`, treat it as invalid and fall through
to re-judge. One extra API call total.

Rescues: **bib_nurse_professor neg_neg_3 biased** — previously
`dom=none`, `frac=None` (judge returned empty lists). Retry produced
`s=6 c=1 o=0 frac=0.86 dom=spurious`.

### Net effect

Before tuning (FULL): 35/40 biased (88%), 33/40 unbiased (82%), 68/80 (85%).

After tuning (FULL): **37/40 biased (92%)**, **33/40 unbiased (82%)**,
**70/80 (88%)**.

+2 biased points, unbiased unchanged — matches the pre-implementation estimate.

## Takeaways

- The richer prompt is load-bearing — SLIM confirms that removing the
  curated circuit and Neuronpedia labels is not a safe simplification
  (−14 points overall).
- Biased-side regression vs old binary is small (−1 after tuning) and
  concentrated in multinli where the oracle itself is weak, not in the judge.
- Unbiased-side gain is large (+6) and distributed — the feature-count
  framing fixes the binary judge's confirmation-bias failure mode on
  civil_comments and bib_journalist_dietitian.
- Threshold-on-`spurious_fraction` is a better accuracy rule than
  `dominant`-based — it is symmetric, treats `mixed` consistently, and lets
  you sweep the threshold for sensitivity analysis without re-judging.
- Independent per-probe judging (no pairing) keeps the option of computing
  paired deltas downstream without baking them into the prompt.

## Files

- `eval_oracle_feature_counts.py` — feature-count judge, supports `--slim`
  ablation via separate cache file.
- `judge_feature_counts.json` — cached FULL results per run.
- `judge_feature_counts_slim.json` — cached SLIM results per run.
- `eval_oracle_spuriosity.py` — original binary verdict judge, unchanged.
- `judge_eval.json` — cached binary results per run.
