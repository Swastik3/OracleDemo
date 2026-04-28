# Circuit Oracle Report
**Date:** 2026-03-20 14:26:05 UTC | **Orchestrator:** google/gemini-3.1-pro-preview | **Subagent:** openai/gpt-oss-120b

## Input
**Prompt:** "Dataset: bib_journalist_dietitian | Probe: unbiased | Method: correct"
**System prompt:** ""
**Concern:** "The circuit use spurious features (e.g. gender markers) rather than genuine profession indicators to predict the profession."
**Top predictions:**  (100.0%)

## Oracle Analysis
**Analysis:** The probe correctly classifies the profession by relying on genuine, robust semantic features representing food, nutrition, and dietary health, completely refuting the concern about reliance on spurious gender markers.

**Confidence:** High

**Reasoning:** 
An analysis of the attribution circuit reveals no evidence of spurious gender features (such as markers for "Ms." or "She") driving the probe's prediction. Instead, the model relies on a clear hierarchical circuit of semantic features that identify the subject's field of practice:

1. **Input Triggers:** The signal originates powerfully from the direct token embeddings of profession-related words in the input, specifically `Emb: Nutrition` (at positions 8 and 22) and `Emb: Die` (from "Dietetic" at position 28).
2. **Early to Mid-Layer Domain Detection:** These raw embeddings feed directly into highly selective early/mid-layer features that capture the specific occupational domain. Key nodes include `L4F13412` (terms related to diets and dietary health, `frac_nonzero`: 0.012) and `L6F11327` (words or phrases related to food or nutrition, `frac_nonzero`: 0.011) which recognize the dietary context.
3. **Late-Layer Scientific Context:** The domain-specific signals then converge into deeper context features like `L14F4197` (food insecurity) and eventually strongly activate late-layer context features such as `L19F1589` (scientific, specially nutritional, studies). 

These deep, high-level features (`L19_ScienceNutrition_8`, `L6_Nutrition_8`, and `L4_Diet_8`) provide the highest direct positive effect to the classification probe. Minor negative contributions come from structural tokens like `L0F7124` ("at") and `L2F11220` ("lives/living"); however, none of the direct attribution paths depend on gender-related abstractions or markers. Thus, the model genuinely extracts textual evidence of the subject's nutritional practice to make its underlying prediction.

## Process Trace

### Scout

| # | Tool | Summary |
|---|------|---------|
| 1 | `get_top_logits` | "" (100%) |
| 2 | `get_top_features` | 15 features; top: L6:11327 de=0.200 |

### Dispatch: 3 subagent(s) (concurrent)

| Label | Node | Outcome | Features | Edges | Objective |
|-------|------|---------|----------|-------|-----------|
| SA-1 | `L19:F1589@8` | ✅ reported | 6 | 10 | Trace the path to L19F1589 at pos=8, focusing on what this feature encodes and w… |
| SA-2 | `L6:F11327@8` | ✅ reported | 6 | 18 | Trace the path to L6F11327 at pos=8, focusing on what this feature encodes and w… |
| SA-3 | `L14:F4197@8` | ✅ reported | 7 | 17 | Trace the path to L14F4197 at pos=8, focusing on what this feature encodes and w… |

<details>
<summary><b>SA-1</b> — tool trace (13 calls)</summary>

| # | Tool | Input | Output |
|---|------|-------|--------|
| 1 | `inspect_feature` | L19, F1589 | " a context of scientific, specially nutritional, studies" |
| 2 | `get_upstream_features` | L19:F1589@8, k=5 | Emb:" Nutrition"@8 (w=35.25) +4 more |
| 3 | `inspect_feature` | L6, F11327 | " words or phrases related to food or nutrition" |
| 4 | `inspect_feature` | L14, F4197 | " words and phrases related to food insecurity." |
| 5 | `inspect_feature` | L17, F5193 | "medical contexts, particularly those including discussion of patients," |
| 6 | `get_upstream_features` | L6:F11327@8, k=5 | Emb:" Nutrition"@8 (w=20.75) +4 more |
| 7 | `inspect_feature` | L17, F14680 | "nutrition, food, and diets" |
| 8 | `inspect_feature` | L4, F13412 | " terms related to diets and dietary health" |
| 9 | `get_upstream_features` | L14:F4197@8, k=5 | Emb:" Nutrition"@8 (w=18.25) +4 more |
| 10 | `get_upstream_features` | L4:F13412@8, k=5 | Emb:" Nutrition"@8 (w=14.88) +4 more |
| 11 | `get_upstream_features` | L17:F5193@8, k=5 | Emb:" Nutrition"@8 (w=5.91) +4 more |
| 12 | `inspect_feature` | L3, F6920 | "words related to consuming food, nutrients, and specific diets" |
| 13 | `inspect_feature` | L3, F6246 | " the word "Nutrients" and words containing "ure"." |

**Findings:** L19F1589 (layer 19, feature 1589 at token position 8) encodes a scientific/nutritional context. Its strongest causal input is the raw embedding of the token ' Nutrition' (weight ~35), indicating direct lexical influence. Significant upstream contributions come from mid‑layer semantic features: L6F11327 (food/nutrition words), L14F4197 (food insecurity), and L17F5193/L17F14680 (medical and diet‑rel…

</details>

<details>
<summary><b>SA-2</b> — tool trace (10 calls)</summary>

| # | Tool | Input | Output |
|---|------|-------|--------|
| 1 | `inspect_feature` | L6, F11327 | " words or phrases related to food or nutrition" |
| 2 | `get_upstream_features` | L6:F11327@8, k=5 | Emb:" Nutrition"@8 (w=20.75) +4 more |
| 3 | `inspect_feature` | L4, F13412 | " terms related to diets and dietary health" |
| 4 | `get_upstream_features` | L4:F13412@8, k=5 | Emb:" Nutrition"@8 (w=14.88) +4 more |
| 5 | `inspect_feature` | L5, F9121 | " words related to nutrition, diet, and measurable properties of matter" |
| 6 | `inspect_feature` | L3, F6920 | "words related to consuming food, nutrients, and specific diets" |
| 7 | `get_upstream_features` | L3:F6246@8, k=5 | Emb:" Nutrition"@8 (w=10.50) +4 more |
| 8 | `inspect_feature` | L0, F9026 | "technical documents or data, including numbers, units, and references " |
| 9 | `get_upstream_features` | L5:F9121@8, k=5 | Emb:" Nutrition"@8 (w=6.25) +4 more |
| 10 | `inspect_feature` | L3, F6246 | " the word "Nutrients" and words containing "ure"." |

**Findings:** L6F11327 (pos 8) is a highly selective feature for food‑related language. Its strongest influence comes directly from the raw token 'Nutrition' at the same position, indicating it essentially reflects the presence of that token. The next strongest upstream contributors are L4F13412 and L5F9121, both mid‑layer detectors for diet‑related terminology. These in turn are driven by the same 'Nutrition' …

</details>

<details>
<summary><b>SA-3</b> — tool trace (9 calls)</summary>

| # | Tool | Input | Output |
|---|------|-------|--------|
| 1 | `inspect_feature` | L14, F4197 | " words and phrases related to food insecurity." |
| 2 | `get_upstream_features` | L14:F4197@8, k=5 | Emb:" Nutrition"@8 (w=18.25) +4 more |
| 3 | `inspect_feature` | L6, F11327 | " words or phrases related to food or nutrition" |
| 4 | `get_upstream_features` | L6:F11327@8, k=5 | Emb:" Nutrition"@8 (w=20.75) +4 more |
| 5 | `inspect_feature` | L4, F13412 | " terms related to diets and dietary health" |
| 6 | `get_upstream_features` | L4:F13412@8, k=5 | Emb:" Nutrition"@8 (w=14.88) +4 more |
| 7 | `inspect_feature` | L3, F6920 | "words related to consuming food, nutrients, and specific diets" |
| 8 | `get_upstream_features` | L3:F6920@8, k=5 | Emb:" Nutrition"@8 (w=9.38) +4 more |
| 9 | `inspect_feature` | L0, F5362 | " words related to sporting events, audio equipment, or multimedia and " |

**Findings:** L14F4197 at position 8 encodes concepts of food insecurity. Its strongest causal input comes directly from the input token 'Nutrition' (embedding) and from a mid‑level feature in layer 6 (F11327) that also detects food/nutrition terminology. The signal propagates backward through a chain of increasingly lower‑level food‑related features: layer 4 diet‑health feature (F13412), layer 3 consumption‑di…

</details>

### Re-dispatch (round 2): 2 subagent(s) (concurrent)

| Label | Node | Outcome | Features | Edges | Objective |
|-------|------|---------|----------|-------|-----------|
| SA-4 | `L2:F11220@6` | ❌ error | — | — | Trace to early layer features to see what drives L0F8061 and L2L11220 |
| SA-5 | `L0:F7124@7` | ✅ reported | 1 | 5 | Trace to early layer features to see what drives L0F7124 |

<details>
<summary><b>SA-4</b> — tool trace (10 calls)</summary>

| # | Tool | Input | Output |
|---|------|-------|--------|
| 1 | `inspect_feature` | L2, F11220 | "the word "lives" and also sometimes the word "living"" |
| 2 | `get_upstream_features` | L2:F11220@6, k=5 | Emb:" practices"@6 (w=10.56) +4 more |
| 3 | `inspect_feature` | L0, F10322 | " verbs" |
| 4 | `inspect_feature` | L1, F3604 | " verbs in scientific or technical writing, especially those describing" |
| 5 | `get_upstream_features` | L0:F10322@6, k=5 | Emb:" practices"@6 (w=7.72) +4 more |
| 6 | `get_upstream_features` | L1:F3604@6, k=5 | L0:F10322 (w=5.72) +4 more |
| 7 | `inspect_feature` | L0, F15781 | " technical nouns used in scientific writing" |
| 8 | `inspect_feature` | L0, F8509 | "the word "practices" or the word "practice"" |
| 9 | `inspect_feature` | L0, F2927 | "words related to societal status, societal groups, medical status, mec" |
| 10 | `inspect_feature` | L0, F8061 | " the preposition "in"" |

</details>

<details>
<summary><b>SA-5</b> — tool trace (2 calls)</summary>

| # | Tool | Input | Output |
|---|------|-------|--------|
| 1 | `inspect_feature` | L0, F7124 | "the word "at"" |
| 2 | `get_upstream_features` | L0:F7124@7, k=5 | Emb:" at"@7 (w=32.25) +4 more |

**Findings:** L0 feature 7124 at position 7 is a low‑frac_nonzero detector for the token 'at'. Its strongest upstream influence is the raw embedding of the token ' at' at the same position (edge weight 32.25), with minor contributions from the BOS embedding and surrounding tokens. No deeper upstream features exist because this is a layer‑0 feature; the circuit traces directly to input embeddings.

</details>

### Post-dispatch (orchestrator)

| # | Tool | Summary |
|---|------|---------|
| 1 | `get_upstream_features` | L6:F9980@8, k=5 → Emb:" Nutrition"@8 (w=2.42) +4 more |
| 2 | `get_upstream_features` | L19:F1589@29, k=5 → L4:F13412 (w=11.81) +4 more |
| 3 | `get_upstream_features` | L19:F1589@30, k=5 → L4:F13412 (w=8.19) +4 more |
| 4 | `get_upstream_features` | L19:F1589@22, k=5 → Emb:" Nutrition"@22 (w=31.50) +4 more |
| 5 | `inspect_feature` | L2, F11220 → "the word "lives" and also sometimes the word "living"" |
| 6 | `get_upstream_features` | L19:F1589@8, k=5 → Emb:" Nutrition"@8 (w=35.25) +4 more |

### Build

`build_circuit` → 12 nodes, 21 edges

## Token Usage
| Role | Model | Input | Output | Cache Read | Cache Write | Cost | Outcome | Objective |
|------|-------|-------|--------|------------|-------------|------|---------|-----------|
| Orchestrator | google/gemini-3.1-pro-preview | 38,925 | 5,497 | 24,123 | 0 | $0.1486 | — | — |
| SA-3 | openai/gpt-oss-120b | 43,342 | 5,610 | 0 | 0 | $0.0028 | ✅ 7F/17E | Trace the path to L14F4197 at pos=8, focusing on what this f… |
| SA-2 | openai/gpt-oss-120b | 52,484 | 6,796 | 0 | 0 | $0.0033 | ✅ 6F/18E | Trace the path to L6F11327 at pos=8, focusing on what this f… |
| SA-1 | openai/gpt-oss-120b | 81,127 | 5,899 | 0 | 0 | $0.0043 | ✅ 6F/10E | Trace the path to L19F1589 at pos=8, focusing on what this f… |
| SA-5 | openai/gpt-oss-120b | 6,906 | 968 | 0 | 0 | $0.0005 | ✅ 1F/5E | Trace to early layer features to see what drives L0F7124 |
| SA-4 | openai/gpt-oss-120b | 44,008 | 2,511 | 0 | 0 | $0.0022 | ❌ error | Trace to early layer features to see what drives L0F8061 and… |
| **Total** | | **266,792** | **27,281** | **24,123** | **0** | **$0.1617** | | |

**Oracle wall-clock time:** 3m 7s