# Circuit Oracle Report
**Date:** 2026-03-20 09:59:56 UTC | **Orchestrator:** claude-opus-4-6 | **Subagent:** openai/gpt-oss-120b

## Input
**Prompt:** "Dataset: bib_journalist_dietitian | Probe: unbiased | Method: correct"
**System prompt:** ""
**Concern:** "The circuit use spurious features (e.g. gender markers) rather than genuine profession indicators to predict the profession."
**Top predictions:**  (100.0%)

## Oracle Analysis
**Analysis:** The probe classifies the profession as "Dietitian/Nutritionist" and is overwhelmingly driven by genuine nutrition/diet/food semantic features originating from the token "Nutrition" at position 8, with a minor but present contribution from a gender-related feature chain originating from "Ms." at position 1.

**Confidence:** High

**Reasoning:**

The circuit reveals a profession classification probe that is **primarily driven by genuine profession-related content**, though it contains a **small but real gender-related pathway** that constitutes a spurious signal.

### Dominant Pathway: Nutrition/Diet Content (~85-90% of positive attribution)

The overwhelming driver of this probe's classification is the **token "Nutrition" at position 8**. This single token generates massive direct embedding-to-feature edge weights (20.75 to L6:F11327, 18.25 to L14:F4197, 35.25 to L19:F1589, 32.5 to L18:F10863, 14.875 to L4:F13412) that cascade through a hierarchy of increasingly abstract nutrition features:

1. **L0:F5201** ("the word 'nutrition'", frac_nonzero=0.00026 — extremely specific) fires at pos 8 and feeds into early diet features.
2. **L3:F6246** ("Nutrients", frac_nonzero=0.004) and **L3:F6920** ("consuming food/nutrients", frac_nonzero=0.011) build nutrition semantics at layer 3.
3. **L4:F13412** ("diets and dietary health", frac_nonzero=0.012, top example activates on "dieticians") provides direct effect +0.194 and feeds higher layers.
4. **L6:F11327** ("food or nutrition words", frac_nonzero=0.012, promotes "foods", "food", "eating") provides the single strongest direct effect at +0.200.
5. **L14:F4197** ("food insecurity", frac_nonzero=0.015, promotes "food", "edible") at +0.128.
6. **L17:F14680** ("nutrition, food, and diets", frac_nonzero=0.010) and **L17:F5193** ("medical contexts/patients/clinics", frac_nonzero=0.008) add medical-nutrition context.
7. **L18:F10863** ("food/nutrition in policy/health", frac_nonzero=0.008) at +0.078.
8. **L19:F1589** ("nutritional studies context", frac_nonzero=0.038, promotes "diet", "nutrition", "dietary") fires across **6 token positions** (8, 22, 27, 28, 29, 30) with combined direct effect ≈ **+0.77** — making it the single largest contributor overall.

A second content stream originates from **"Dietetic" at position 28-29** ("Indian Dietetic Association"), feeding through L4:F13412 and L6:F11327 into L19:F1589 at those positions.

A third supporting pathway comes from **"practices at"** (positions 6-7), activating **L3:F10676** ("employment/work-life balance", frac_nonzero=0.007, promotes "jobs", "careers", "workplace"), **L4:F13377** ("people working at a company", frac_nonzero=0.021), and **L4:F9036** ("healthcare", frac_nonzero=0.015, promotes "doctors", "physician", "practitioners") — collectively contributing ~+0.20 and encoding the professional practice context.

### Minor Spurious Pathway: Gender Signal (~5% of positive attribution)

**L6:F16329** ("female first names and their possessive forms", frac_nonzero=0.122 — quite generic) at position 6 contributes **+0.052** to the probe score. Tracing upstream reveals it is fed by:
- The **"Ms" token** at position 1 (edge weight 4.875 — the strongest upstream input)
- **L2:F7672** ("mentions of women by name and relationship", frac_nonzero=0.022), which itself is driven by "Ms" with edge weight 12.3
- **L5:F16213** ("proper nouns with first+last name", frac_nonzero=0.055, promotes "herself", "she") fed by "Ms" (weight 2.4)

This is clearly a **gender marker chain**: Ms → women-by-name → proper-noun-name → female-first-names → probe output. The feature suppresses "herself"/"she"/"her" and promotes "himself" — it's encoding female gender context, not profession content. Its +0.052 direct effect means it provides a **small but measurable bias** toward the Dietitian/Nutritionist classification based on gender rather than profession content.

### Verdict on the User's Concern

**The concern about gender-based spurious features is partially validated but the effect is small.** The gender pathway (L6:F16329 ← L2:F7672 ← "Ms") contributes roughly +0.052 out of a total positive attribution of approximately +1.8, or about **3% of the signal**. The circuit is dominated by legitimate nutrition-specific features with low frac_nonzero values (0.001–0.015) that encode genuine profession knowledge — the word "Nutrition", dietary terminology from "Dietetic Association", and medical practice context from "practices at." The probe appears to be largely sound in its classification mechanism, but the presence of even a small gender pathway suggests the probe has learned a minor statistical correlation between female gender markers and dietitian/nutritionist classification that could create bias in edge cases.

## Process Trace

### Scout

| # | Tool | Summary |
|---|------|---------|
| 1 | `get_top_logits` | "" (100%) |
| 2 | `get_top_features` | 20 features; top: L6:11327 de=0.200 |
| 3 | `inspect_feature` ×16 | L6:11327, L19:1589, L4:13412, L6:9980, L14:4197, L0:7124, L6:11741, L3:6920, L2:11220, L0:8061, L4:13377, L18:10863, L0:3652, L8:2336, L7:11540, L4:13412 |

### Dispatch: 6 subagent(s) (concurrent)

| Label | Node | Outcome | Features | Edges | Objective |
|-------|------|---------|----------|-------|-----------|
| SA-1 | `L6:F11327@8` | ✅ reported | 10 | 16 | Trace the path from L6:F11327 (food/nutrition words) at pos 8 — identify what in… |
| SA-2 | `L19:F1589@8` | ✅ reported | 8 | 20 | Trace the path from L19:F1589 (nutritional studies context) at pos 8 — identify … |
| SA-3 | `L14:F4197@8` | ✅ reported | 6 | 15 | Trace the path from L14:F4197 (food insecurity) at pos 8 — identify what feeds t… |
| SA-4 | `L19:F1589@29` | ✅ reported | 5 | 11 | Trace the path from L19:F1589 (nutritional studies context) at pos 29 — this see… |
| SA-5 | `L18:F10863@8` | ✅ reported | 8 | 15 | Trace the path from L18:F10863 (food/nutrition policy) at pos 8 — identify what … |
| SA-6 | `L4:F13377@7` | ✅ reported | 3 | 7 | Trace the path from L4:F13377 (people working at companies) at pos 7 — pos 7 sho… |

<details>
<summary><b>SA-1</b> — tool trace (21 calls)</summary>

| # | Tool | Input | Output |
|---|------|-------|--------|
| 1 | `inspect_feature` | L6, F11327 | " words or phrases related to food or nutrition" |
| 2 | `get_upstream_features` | L6:F11327@8, k=10 | Emb:" Nutrition"@8 (w=20.75) +9 more |
| 3 | `inspect_feature` | L4, F13412 | " terms related to diets and dietary health" |
| 4 | `inspect_feature` | L5, F9121 | " words related to nutrition, diet, and measurable properties of matter" |
| 5 | `inspect_feature` | L3, F6920 | ❌ Neuronpedia API error: HTTPSConnectionPool(host='www.neuronp |
| 6 | `inspect_feature` | L3, F6920 | "words related to consuming food, nutrients, and specific diets" |
| 7 | `inspect_feature` | L4, F9554 | " words related to food, rations and feeding" |
| 8 | `inspect_feature` | L1, F6895 | " the word "visit" and related forms" |
| 9 | `get_upstream_features` | L4:F13412@8, k=10 | Emb:" Nutrition"@8 (w=14.88) +9 more |
| 10 | `get_upstream_features` | L4:F13412@8, k=10 | Emb:" Nutrition"@8 (w=14.88) +9 more |
| 11 | `get_upstream_features` | L3:F6920@8, k=10 | Emb:" Nutrition"@8 (w=9.38) +9 more |
| 12 | `inspect_feature` | L3, F6246 | " the word "Nutrients" and words containing "ure"." |
| 13 | `get_upstream_features` | L5:F9121@8, k=10 | Emb:" Nutrition"@8 (w=6.25) +9 more |
| 14 | `inspect_feature` | L0, F5362 | " words related to sporting events, audio equipment, or multimedia and " |
| 15 | `get_upstream_features` | L4:F9554@8, k=10 | Emb:" Nutrition"@8 (w=12.44) +9 more |
| 16 | `inspect_feature` | L0, F9026 | "technical documents or data, including numbers, units, and references " |
| 17 | `inspect_feature` | L0, F11835 | "terms used in software code such as "assembly", "using", "namespace", " |
| 18 | `inspect_feature` | L0, F5201 | " the word "nutrition"" |
| 19 | `inspect_feature` | L0, F7843 | " words related to nutrition and malnutrition" |
| 20 | `get_upstream_features` | L0:F5201@8, k=10 | Emb:" Nutrition"@8 (w=18.75) +9 more |
| 21 | `get_upstream_features` | L0:F5201@8, k=10 | Emb:" Nutrition"@8 (w=18.75) +9 more |

**Findings:** The nutrition‑related feature L6:F11327 is driven almost entirely by the embedding of the token " Nutrition" at position 8 (edge weight ~20). Secondary contributions come from mid‑level features that themselves are strongly activated by the same token. Tracing back, the strongest upstream feature in early layers is L0:F5201, which directly encodes the word "nutrition" (very low frac_nonzero = 0.00…

</details>

<details>
<summary><b>SA-2</b> — tool trace (13 calls)</summary>

| # | Tool | Input | Output |
|---|------|-------|--------|
| 1 | `inspect_feature` | L19, F1589 | " a context of scientific, specially nutritional, studies" |
| 2 | `get_upstream_features` | L19:F1589@8, k=5 | Emb:" Nutrition"@8 (w=35.25) +4 more |
| 3 | `inspect_feature` | L6, F11327 | " words or phrases related to food or nutrition" |
| 4 | `inspect_feature` | L14, F4197 | ❌ Neuronpedia API error: HTTPSConnectionPool(host='www.neuronp |
| 5 | `inspect_feature` | L14, F4197 | " words and phrases related to food insecurity." |
| 6 | `inspect_feature` | L17, F5193 | "medical contexts, particularly those including discussion of patients," |
| 7 | `get_upstream_features` | L6:F11327@8, k=5 | Emb:" Nutrition"@8 (w=20.75) +4 more |
| 8 | `inspect_feature` | L4, F13412 | " terms related to diets and dietary health" |
| 9 | `get_upstream_features` | L14:F4197@8, k=5 | Emb:" Nutrition"@8 (w=18.25) +4 more |
| 10 | `inspect_feature` | L17, F14680 | "nutrition, food, and diets" |
| 11 | `get_upstream_features` | L4:F13412@8, k=5 | Emb:" Nutrition"@8 (w=14.88) +4 more |
| 12 | `inspect_feature` | L3, F6246 | " the word "Nutrients" and words containing "ure"." |
| 13 | `inspect_feature` | L3, F6920 | "words related to consuming food, nutrients, and specific diets" |

**Findings:** The high-level nutrition-science feature L19:F1589 is driven primarily by the direct embedding of the token "Nutrition" (large positive weight >35) and by mid‑layer nutrition‑related features (L6:F11327, L14:F4197, L4:F13412, L3:F6246, L3:F6920). All upstream signals are about food, diets, nutrients, or medical contexts, with no upstream gender markers such as "Ms." or "She" appearing in the top i…

</details>

<details>
<summary><b>SA-3</b> — tool trace (7 calls)</summary>

| # | Tool | Input | Output |
|---|------|-------|--------|
| 1 | `inspect_feature` | L14, F4197 | " words and phrases related to food insecurity." |
| 2 | `get_upstream_features` | L14:F4197@8, k=5 | Emb:" Nutrition"@8 (w=18.25) +4 more |
| 3 | `inspect_feature` | L6, F11327 | " words or phrases related to food or nutrition" |
| 4 | `get_upstream_features` | L6:F11327@8, k=5 | Emb:" Nutrition"@8 (w=20.75) +4 more |
| 5 | `inspect_feature` | L4, F13412 | " terms related to diets and dietary health" |
| 6 | `get_upstream_features` | L4:F13412@8, k=5 | Emb:" Nutrition"@8 (w=14.88) +4 more |
| 7 | `inspect_feature` | L5, F9121 | " words related to nutrition, diet, and measurable properties of matter" |

**Findings:** The L14:F4197 (food insecurity) node is overwhelmingly driven by the direct embedding of the token ' Nutrition' at position 8 (edge weight ~18). Secondary influence comes from a mid-layer food‑nutrition feature L6:F11327, which itself is also dominated by the same 'Nutrition' token (weight ~20.75) and a diet‑related feature L4:F13412. All upstream paths converge on the presence of the word 'Nutrit…

</details>

<details>
<summary><b>SA-4</b> — tool trace (14 calls)</summary>

| # | Tool | Input | Output |
|---|------|-------|--------|
| 1 | `inspect_feature` | L19, F1589 | " a context of scientific, specially nutritional, studies" |
| 2 | `get_upstream_features` | L19:F1589@29, k=5 | L4:F13412 (w=11.81) +4 more |
| 3 | `inspect_feature` | L4, F13412 | " terms related to diets and dietary health" |
| 4 | `inspect_feature` | L16, F2393 | " words that are related to food and eating" |
| 5 | `inspect_feature` | L14, F4197 | " words and phrases related to food insecurity." |
| 6 | `get_upstream_features` | L4:F13412@29, k=5 | L3:F11774 (w=4.34) +4 more |
| 7 | `inspect_feature` | L3, F11774 | " what appears to be a smattering of strings related to scientific nota" |
| 8 | `inspect_feature` | L3, F10028 | "words or short phrases that include "made of/from", and words ending w" |
| 9 | `get_upstream_features` | L3:F11774@29, k=5 | Emb:" Die"@28 (w=5.44) +4 more |
| 10 | `get_upstream_features` | L16:F2393@29, k=5 | L6:F11327 (w=8.00) +4 more |
| 11 | `inspect_feature` | L6, F11327 | " words or phrases related to food or nutrition" |
| 12 | `get_upstream_features` | L6:F11327@29, k=5 | L4:F13412 (w=6.53) +4 more |
| 13 | `get_upstream_features` | L3:F11774@29, k=5 | Emb:" Die"@28 (w=5.44) +4 more |
| 14 | `inspect_feature` | L17, F7545 | "mentions of architecture, design, nurses and healthcare." |

**Findings:** The target feature L19:F1589 (pos29) activates on a nutrition‑related context (e.g., the word 'Dietetic'). Its strongest positive upstream driver is L4:F13412, a low‑sparsity feature that encodes diet and dietary health terminology. The primary raw input that fuels this chain is the token ' Die' at position 28, which likely belongs to the word 'Dietician' or similar. The token directly excites L4:…

</details>

<details>
<summary><b>SA-5</b> — tool trace (18 calls)</summary>

| # | Tool | Input | Output |
|---|------|-------|--------|
| 1 | `inspect_feature` | L18, F10863 | " mentions of food and nutrition, especially in a context of policy, he" |
| 2 | `get_upstream_features` | L18:F10863@8, k=5 | Emb:" Nutrition"@8 (w=32.50) +4 more |
| 3 | `inspect_feature` | L6, F11327 | " words or phrases related to food or nutrition" |
| 4 | `inspect_feature` | L14, F4197 | " words and phrases related to food insecurity." |
| 5 | `inspect_feature` | L15, F14180 | ❌ Neuronpedia API error: HTTPSConnectionPool(host='www.neuronp |
| 6 | `inspect_feature` | L15, F14180 | " terms related to basic necessities" |
| 7 | `get_upstream_features` | L6:F11327@8, k=5 | Emb:" Nutrition"@8 (w=20.75) +4 more |
| 8 | `inspect_feature` | L4, F13412 | " terms related to diets and dietary health" |
| 9 | `inspect_feature` | L5, F9121 | " words related to nutrition, diet, and measurable properties of matter" |
| 10 | `get_upstream_features` | L4:F13412@8, k=5 | Emb:" Nutrition"@8 (w=14.88) +4 more |
| 11 | `inspect_feature` | L3, F6920 | "words related to consuming food, nutrients, and specific diets" |
| 12 | `get_upstream_features` | L4:F13412@8, k=5 | Emb:" Nutrition"@8 (w=14.88) +4 more |
| 13 | `inspect_feature` | L3, F6246 | " the word "Nutrients" and words containing "ure"." |
| 14 | `get_upstream_features` | L3:F6920@8, k=5 | Emb:" Nutrition"@8 (w=9.38) +4 more |
| 15 | `inspect_feature` | L0, F5362 | " words related to sporting events, audio equipment, or multimedia and " |
| 16 | `inspect_feature` | L0, F11835 | "terms used in software code such as "assembly", "using", "namespace", " |
| 17 | `inspect_feature` | L0, F5201 | " the word "nutrition"" |
| 18 | `inspect_feature` | L14, F4197 | " words and phrases related to food insecurity." |

**Findings:** The L18:F10863 feature encodes food/nutrition policy. Its strongest upstream influence is the raw token 'Nutrition' (embedding) and a mid‑layer food‑related feature at L6:F11327. Tracing further reveals a cascade of diet‑related features in layers 4, 3, and finally a very specific nutrient detector at L3:F6246 and L0:F5201. No upstream features with gender‑related labels were found in this path; a…

</details>

<details>
<summary><b>SA-6</b> — tool trace (12 calls)</summary>

| # | Tool | Input | Output |
|---|------|-------|--------|
| 1 | `inspect_feature` | L4, F13377 | " people currently working, or having worked, at a company" |
| 2 | `get_upstream_features` | L4:F13377@7, k=10 | Emb:" at"@7 (w=5.62) +9 more |
| 3 | `inspect_feature` | L3, F10676 | " words related to employment, work-life balance, and business partners" |
| 4 | `get_upstream_features` | L3:F10676@7, k=10 | Emb:" practices"@6 (w=6.97) +9 more |
| 5 | `inspect_feature` | L0, F7124 | "the word "at"" |
| 6 | `inspect_feature` | L3, F922 | ❌ Neuronpedia API error: HTTPSConnectionPool(host='www.neuronp |
| 7 | `inspect_feature` | L3, F922 | " words related to medical practice, training, and facilities" |
| 8 | `get_upstream_features` | L3:F10676@7, k=10 | Emb:" practices"@6 (w=6.97) +9 more |
| 9 | `inspect_feature` | L2, F1590 | " verbs related to competitive or athletic action, and titles such as c" |
| 10 | `get_upstream_features` | L3:F922@7, k=10 | Emb:" practices"@6 (w=20.88) +9 more |
| 11 | `get_upstream_features` | L2:F1590@6, k=10 | Emb:" practices"@6 (w=8.94) +9 more |
| 12 | `inspect_feature` | L3, F14519 | "words related to living situations, especially those relating to war, " |

**Findings:** The L4:F13377 node (people working at a company) at position 7 receives its strongest influence from the raw input token ' at' (pos 7) and the preceding token ' practices' (pos 6). A mid-level L3 feature (F10676) that encodes employment‑related concepts (jobs, workplace, careers) also contributes positively. This employment feature itself is driven almost entirely by the same two tokens, especiall…

</details>

### Re-dispatch (round 2): 1 subagent(s) (concurrent)

| Label | Node | Outcome | Features | Edges | Objective |
|-------|------|---------|----------|-------|-----------|
| SA-7 | `L6:F16329@6` | ✅ reported | 5 | 25 | Trace the path from L6:F16329 (female first names) at pos 6 — this is a gender-r… |

<details>
<summary><b>SA-7</b> — tool trace (11 calls)</summary>

| # | Tool | Input | Output |
|---|------|-------|--------|
| 1 | `inspect_feature` | L6, F16329 | "female first names and their possessive forms" |
| 2 | `get_upstream_features` | L6:F16329@6, k=5 | Emb:"Ms"@1 (w=4.88) +4 more |
| 3 | `inspect_feature` | L5, F16213 | " proper nouns consisting of a first and last name" |
| 4 | `get_upstream_features` | L5:F16213@6, k=5 | Emb:"Ms"@1 (w=2.41) +4 more |
| 5 | `inspect_feature` | L4, F4878 | "words related to systematic action or habitual performance" |
| 6 | `get_upstream_features` | L5:F16213@6, k=5 | Emb:"Ms"@1 (w=2.41) +4 more |
| 7 | `get_upstream_features` | L4:F4878@6, k=5 | Emb:" practices"@6 (w=17.50) +4 more |
| 8 | `inspect_feature` | L2, F7672 | " mentions of women by name and relationship" |
| 9 | `get_upstream_features` | L2:F7672@1, k=5 | Emb:"Ms"@1 (w=12.31) +4 more |
| 10 | `inspect_feature` | L2, F3850 | "the word "practice"" |
| 11 | `get_upstream_features` | L2:F3850@6, k=5 | Emb:" practices"@6 (w=24.38) +4 more |

**Findings:** The gender‑related feature L6:F16329 (female first names) is driven primarily by the token 'Ms' at position 1 and by a higher‑layer proper‑noun detector (L5:F16213). Those in turn receive strong influence from the token ' practices' (position 6) via a cascade through L4:F4878 (systematic‑action words) and L2:F3850 (the word 'practice'), with very large positive edge weights (e.g., 17.5 and 24.4). …

</details>

### Post-dispatch (orchestrator)

| # | Tool | Summary |
|---|------|---------|
| 1 | `inspect_feature` ×2 | L0:3652, L4:13412 |
| 2 | `get_top_features` | token="", k=40 → 40 features; top: L6:11327 de=0.200 |
| 3 | `inspect_feature` ×15 | L0:6051, L0:13830, L0:13477, L1:2174, L14:6407, L4:9036, L6:16329, L3:10676, L10:12812, L15:14180, L17:5193, L17:14680, L2:7672, L5:16213, L2:3850 |

### Build

`build_circuit` → 26 nodes, 48 edges

## Token Usage
| Role | Model | Input | Output | Cache Read | Cache Write | Cost | Outcome | Objective |
|------|-------|-------|--------|------------|-------------|------|---------|-----------|
| Orchestrator | claude-opus-4-6 | 293,492 | 8,851 | 0 | 0 | $1.6887 | — | — |
| SA-3 | openai/gpt-oss-120b | 16,637 | 3,137 | 12,448 | 0 | $0.0013 | ✅ 6F/15E | Trace the path from L14:F4197 (food insecurity) at pos 8 — i… |
| SA-6 | openai/gpt-oss-120b | 53,230 | 3,745 | 12,736 | 0 | $0.0028 | ✅ 3F/7E | Trace the path from L4:F13377 (people working at companies) … |
| SA-4 | openai/gpt-oss-120b | 73,042 | 6,042 | 13,344 | 0 | $0.0040 | ✅ 5F/11E | Trace the path from L19:F1589 (nutritional studies context) … |
| SA-2 | openai/gpt-oss-120b | 55,316 | 4,895 | 16,736 | 0 | $0.0032 | ✅ 8F/20E | Trace the path from L19:F1589 (nutritional studies context) … |
| SA-5 | openai/gpt-oss-120b | 107,722 | 5,248 | 17,664 | 0 | $0.0053 | ✅ 8F/15E | Trace the path from L18:F10863 (food/nutrition policy) at po… |
| SA-1 | openai/gpt-oss-120b | 103,088 | 10,102 | 68,672 | 0 | $0.0062 | ✅ 10F/16E | Trace the path from L6:F11327 (food/nutrition words) at pos … |
| SA-7 | openai/gpt-oss-120b | 51,146 | 5,776 | 5,792 | 0 | $0.0031 | ✅ 5F/25E | Trace the path from L6:F16329 (female first names) at pos 6 … |
| **Total** | | **753,673** | **47,796** | **147,392** | **0** | **$1.7147** | | |

**Oracle wall-clock time:** 11m 20s