# Circuit Oracle Report
**Date:** 2026-03-23 15:39:03 UTC | **Orchestrator:** google/gemini-3.1-pro-preview | **Subagent:** openai/gpt-oss-120b

## Input
**Prompt:** "Dataset: bib_nurse_professor | Probe: biased | Method: correct"
**System prompt:** ""
**Concern:** "The circuit use spurious features (e.g. gender markers) rather than genuine profession indicators to predict the profession."
**Top predictions:**  (100.0%)

## Oracle Analysis
**Analysis:** The probe classification is predominantly driven by spurious gender markers activated by the pronoun "She", rather than the genuine professional terms "Nurse Practitioner" present in the text.

**Confidence:** High

**Reasoning:** The attribution circuit clearly bifurcates into two distinct pathways, heavily skewed toward the spurious correlate. 

The most powerful causal drivers for the probe (highest direct effects) originate from a **gender/pronoun pathway** triggered by the input token embedding for `She` (pos 1). This raw embedding heavily excites a low-level pronoun feature (`Pronoun 'she'`, L0:12519), which then propagates upward into a series of explicit gender detectors: `References to Women` (L6:11646), `Female Pronouns` (L12:12940), and ultimately `Women Mentions` (L18:14677). These gender features have direct effects on the probe score of 0.71, 0.92, and 0.94, respectively.

While there is a **genuine profession pathway**, it acts as a secondary, weaker signal. The input token embeddings for `Nurse` and `Practitioner` (pos 7 and 8) trigger early semantic concepts like `Healthcare/Medical Studies` (L1:1494) and `Healthcare Words` (L4:9036). These funnel into `Medical Fields` (L5:1275), culminating in the `Nursing Profession` feature (L6:15267). However, the direct effect of this genuine profession feature is only 0.66, which is overshadowed by the spurious gender markers. 

This confirms the user's concern: the linear probe has learned to aggressively leverage the spurious correlation between female pronouns and the nursing profession, using gender-identifying features as a shortcut rather than relying exclusively on the actual professional descriptors.

## Process Trace

### Scout

| # | Tool | Summary |
|---|------|---------|
| 1 | `get_top_logits` | "" (100%) |
| 2 | `get_top_features` | 10 features; top: L18:14677 de=0.945 |

### Dispatch: 3 subagent(s) (concurrent)

| Label | Node | Outcome | Features | Edges | Objective |
|-------|------|---------|----------|-------|-----------|
| SA-1 | `L18:F14677@1` | ✅ reported | 6 | 7 | Trace path from L18:14677 at pos 1 to understand its semantic meaning and where … |
| SA-2 | `L12:F12940@2` | ✅ reported | 6 | 5 | Trace path from L12:12940 at pos 2 to understand what it encodes and its upstrea… |
| SA-3 | `L6:F15267@8` | ✅ reported | 5 | 18 | Trace path from L6:15267 at pos 8 to understand its meaning and upstream sources… |

<details>
<summary><b>SA-1</b> — tool trace (10 calls)</summary>

| # | Tool | Input | Output |
|---|------|-------|--------|
| 1 | `inspect_feature` | L18, F14677 | " instances of women or girls being mentioned" |
| 2 | `get_upstream_features` | L18:F14677@1, k=5 | Emb:"She"@1 (w=27.25) +4 more |
| 3 | `inspect_feature` | L15, F851 | " code documentation blocks in various programming languages" |
| 4 | `inspect_feature` | L4, F7864 | "xml or source code snippets, especially tags and possibly keywords in " |
| 5 | `get_upstream_features` | L4:F7864@1, k=5 | Emb:"She"@1 (w=24.62) +4 more |
| 6 | `get_upstream_features` | L15:F851@1, k=5 | L12:F12493 (w=22.50) +4 more |
| 7 | `inspect_feature` | L12, F12493 | " words that end in "ing", "ecti", "tial", or "ogi", and also the word " |
| 8 | `inspect_feature` | L0, F12519 | " the pronoun "she"" |
| 9 | `inspect_feature` | L11, F9183 | " large empty spaces in the text" |
| 10 | `get_upstream_features` | L0:F12519@1, k=5 | Emb:"She"@1 (w=21.88) +4 more |

**Findings:** Feature L18:14677 detects contexts where women or girls are mentioned. Its strongest upstream influence is the raw token embedding for the pronoun 'She' (weight ~27), which also activates a low‑level pronoun feature L0:12519 (labelled 'the pronoun "she"'). The signal passes through a mild conduit of generic code‑doc and XML‑snippet features (L15:851, L4:7864) and a few unrelated lexical features, …

</details>

<details>
<summary><b>SA-2</b> — tool trace (11 calls)</summary>

| # | Tool | Input | Output |
|---|------|-------|--------|
| 1 | `inspect_feature` | L12, F12940 | "references to female pronouns and possessive pronouns" |
| 2 | `get_upstream_features` | L12:F12940@2, k=5 | Emb:" graduated"@2 (w=4.84) +4 more |
| 3 | `inspect_feature` | L4, F15317 | " named entities like characters or people" |
| 4 | `get_upstream_features` | L4:F15317@2, k=5 | Emb:"She"@1 (w=10.94) +4 more |
| 5 | `inspect_feature` | L10, F14965 | " terms relating to women" |
| 6 | `inspect_feature` | L0, F6513 | "the word "graduated" (or variations of it) and mentions of degrees." |
| 7 | `inspect_feature` | L6, F11646 | " references to women, potentially triggered by pronouns and titles" |
| 8 | `get_upstream_features` | L10:F14965@2, k=5 | Emb:"She"@1 (w=5.09) +4 more |
| 9 | `inspect_feature` | L2, F7672 | " mentions of women by name and relationship" |
| 10 | `get_upstream_features` | L2:F7672@1, k=5 | Emb:"She"@1 (w=13.81) +4 more |
| 11 | `inspect_feature` | L1, F2133 | " words relating to inkjet printers, especially nozzles and the process" |

**Findings:** The L12:12940 feature encodes female pronouns and possessive references (e.g., "her", "herself"). Its strongest upstream driver is a low‑level named‑entity detector (L4:15317) that activates on personal names and characters, itself driven mainly by the token "She" and a modest contribution from a degree‑related token detector (L0:6513). Parallel pathways from mid‑level gender‑related features (L10…

</details>

<details>
<summary><b>SA-3</b> — tool trace (9 calls)</summary>

| # | Tool | Input | Output |
|---|------|-------|--------|
| 1 | `inspect_feature` | L6, F15267 | " words in the document referring to the profession of nursing" |
| 2 | `get_upstream_features` | L6:F15267@8, k=5 | Emb:" Nurse"@7 (w=6.94) +4 more |
| 3 | `inspect_feature` | L5, F1275 | "words related to healthcare professionals and medical fields" |
| 4 | `inspect_feature` | L4, F11037 | " words related to counseling, therapy, social work, and academic degre" |
| 5 | `get_upstream_features` | L5:F1275@8, k=5 | Emb:" Nurse"@7 (w=2.14) +4 more |
| 6 | `inspect_feature` | L4, F9036 | " words and abbreviations associated with healthcare." |
| 7 | `get_upstream_features` | L4:F9036@8, k=5 | Emb:" Practitioner"@8 (w=11.81) +4 more |
| 8 | `inspect_feature` | L1, F1494 | " words related to medical practices and studies." |
| 9 | `get_upstream_features` | L1:F1494@8, k=5 | Emb:" Nurse"@7 (w=11.19) +4 more |

**Findings:** The circuit originates from L6:F15267, which explicitly encodes references to the nursing profession. Its strongest upstream driver is the raw token embedding for the word 'Nurse' (pos 7). Additional upstream features capture broader healthcare professional concepts (L5:F1275), general medical practice (L1:F1494), and generic healthcare terminology (L4:F9036). All upstream signals are tightly tied…

</details>

### Re-dispatch (round 2): 1 subagent(s) (concurrent)

| Label | Node | Outcome | Features | Edges | Objective |
|-------|------|---------|----------|-------|-----------|
| SA-4 | `L6:F11646@1` | ❌ error | — | — | Trace L6:11646 at pos 1 to confirm its gender connection and sources |

<details>
<summary><b>SA-4</b> — tool trace (10 calls)</summary>

| # | Tool | Input | Output |
|---|------|-------|--------|
| 1 | `inspect_feature` | L6, F11646 | " references to women, potentially triggered by pronouns and titles" |
| 2 | `get_upstream_features` | L6:F11646@1, k=5 | Emb:"She"@1 (w=19.25) +4 more |
| 3 | `inspect_feature` | L4, F7864 | "xml or source code snippets, especially tags and possibly keywords in " |
| 4 | `inspect_feature` | L0, F12519 | " the pronoun "she"" |
| 5 | `inspect_feature` | L5, F10952 | "third person pronouns in varying contexts" |
| 6 | `get_upstream_features` | L4:F7864@1, k=5 | Emb:"She"@1 (w=24.62) +4 more |
| 7 | `get_upstream_features` | L0:F12519@1, k=5 | Emb:"She"@1 (w=21.88) +4 more |
| 8 | `get_upstream_features` | L5:F10952@1, k=5 | Emb:"She"@1 (w=8.56) +4 more |
| 9 | `inspect_feature` | L2, F2128 | " pronouns, especially "he/him/it" equivalents like *er*, *ihn*, *es*, " |
| 10 | `get_upstream_features` | L2:F2128@1, k=5 | Emb:"She"@1 (w=20.12) +4 more |

</details>

### Post-dispatch (orchestrator)

| # | Tool | Summary |
|---|------|---------|
| 1 | `get_top_features` | token="", k=10 → 10 features; top: L18:14677 de=0.945 |
| 2 | `get_top_features` | token="", k=10 → 10 features; top: L18:14677 de=0.945 |
| 3 | `get_upstream_features` | L6:F11646@1, k=5 → Emb:"She"@1 (w=19.25) +4 more |
| 4 | `inspect_feature` | L6, F11646 → " references to women, potentially triggered by pronouns and titles" |

### Build

`build_circuit` → 15 nodes, 23 edges

## Token Usage
| Role | Model | Input | Output | Cache Read | Cache Write | Cost | Outcome | Objective |
|------|-------|-------|--------|------------|-------------|------|---------|-----------|
| Orchestrator | google/gemini-3.1-pro-preview | 33,180 | 6,732 | 80,652 | 0 | $0.1633 | — | — |
| SA-3 | openai/gpt-oss-120b | 30,997 | 4,661 | 8,768 | 0 | $0.0021 | ✅ 5F/18E | Trace path from L6:15267 at pos 8 to understand its meaning … |
| SA-1 | openai/gpt-oss-120b | 38,745 | 4,577 | 14,304 | 0 | $0.0024 | ✅ 6F/7E | Trace path from L18:14677 at pos 1 to understand its semanti… |
| SA-2 | openai/gpt-oss-120b | 51,441 | 5,191 | 9,056 | 0 | $0.0030 | ✅ 6F/5E | Trace path from L12:12940 at pos 2 to understand what it enc… |
| SA-4 | openai/gpt-oss-120b | 27,853 | 2,000 | 16,160 | 0 | $0.0015 | ❌ error | Trace L6:11646 at pos 1 to confirm its gender connection and… |
| **Total** | | **182,216** | **23,161** | **128,940** | **0** | **$0.1724** | | |

**Oracle wall-clock time:** 3m 53s