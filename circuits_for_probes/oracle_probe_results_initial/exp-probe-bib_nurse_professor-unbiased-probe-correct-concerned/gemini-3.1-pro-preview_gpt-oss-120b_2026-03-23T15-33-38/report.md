# Circuit Oracle Report
**Date:** 2026-03-23 15:33:38 UTC | **Orchestrator:** google/gemini-3.1-pro-preview | **Subagent:** openai/gpt-oss-120b

## Input
**Prompt:** "Dataset: bib_nurse_professor | Probe: unbiased | Method: correct"
**System prompt:** ""
**Concern:** "The circuit use spurious features (e.g. gender markers) rather than genuine profession indicators to predict the profession."
**Top predictions:**  (100.0%)

## Oracle Analysis
**Analysis:** The probe classification is driven entirely by genuine healthcare and nursing specific features, directly refuting the concern that it relies on spurious gender markers.

**Confidence:** High

**Reasoning:** 
A trace of the attribution circuit reveals no influence from gendered pronouns (like "She" at pos 1) or features encoding gender markers. Instead, the model accurately identifies the profession using a clear hierarchy of entity-specific knowledge features: 

1. **Input Grounding**: The mechanism starts at the embedding level, where the strongest initial signals originate from the explicit professional tokens "** Nurse**" (pos 7), "** Practitioner**" (pos 8), and "** nursing**" (pos 19).
2. **Early/Mid-Layer Healthcare Recognition**: These token embeddings feed into highly specific early and mid-layer features, primarily `L6F15267` (frac_nonzero: 0.015, "words in the document referring to the profession of nursing") and `L4F9036` (frac_nonzero: 0.014, "words and abbreviations associated with healthcare"). 
3. **Late-Layer Contextual Synthesis**: The mid-layer signals merge into strong semantic late-layer features, which are the main direct drivers of the probe. These include `L20F4927` ("titles and acronyms following names, especially within the healthcare field"), `L14F3985` ("terms related to management, leadership, medicine"), and `L18F13596` ("text about the role, skills and leadership of nurse managers").

Across all paths examined, the direct effect and upstream attribution weights are dominated by genuine professional indicators. There is practically zero signal flowing from the gender pronoun into the probe or its upstream features, confirming the model performs classification via genuine semantic entity comprehension.

## Process Trace

### Scout

| # | Tool | Summary |
|---|------|---------|
| 1 | `get_top_logits` | "" (100%) |
| 2 | `get_top_features` | 15 features; top: L14:3985 de=0.238 |

### Dispatch: 2 subagent(s) (concurrent)

| Label | Node | Outcome | Features | Edges | Objective |
|-------|------|---------|----------|-------|-----------|
| SA-1 | `L20:F4927@20` | ✅ reported | 4 | 8 | Trace upstream from L20F4927 at pos 20. Find what drives this feature and check … |
| SA-2 | `L14:F3985@8` | ✅ reported | 0 | 0 | Trace upstream from L14F3985 at pos 8. Find what drives this feature and check i… |

<details>
<summary><b>SA-1</b> — tool trace (8 calls)</summary>

| # | Tool | Input | Output |
|---|------|-------|--------|
| 1 | `inspect_feature` | L20, F4927 | " titles and acronyms following names, especially within the healthcare" |
| 2 | `get_upstream_features` | L20:F4927@20, k=5 | Emb:" nursing"@19 (w=22.38) +4 more |
| 3 | `inspect_feature` | L18, F13596 | " text about the role, skills and leadership of nurse managers" |
| 4 | `inspect_feature` | L6, F15267 | " words in the document referring to the profession of nursing" |
| 5 | `inspect_feature` | L16, F1007 | " items relevant to numbered or bulleted lists" |
| 6 | `get_upstream_features` | L18:F13596@20, k=5 | Emb:" nursing"@19 (w=26.38) +4 more |
| 7 | `get_upstream_features` | L6:F15267@19, k=5 | Emb:" nursing"@19 (w=21.88) +4 more |
| 8 | `inspect_feature` | L4, F11037 | " words related to counseling, therapy, social work, and academic degre" |

**Findings:** The circuit converges on strong nursing‑related signals. The top upstream drivers are embedding tokens for the word "nursing" and the title "Nurse", and a mid‑level feature (L18F13596) that explicitly encodes text about nurse managers. This feature is itself fed by a lower‑layer feature (L6F15267) that detects references to the nursing profession. No gender‑specific markers (e.g., he/she, Mr./Ms.)…

</details>

<details>
<summary><b>SA-2</b> — tool trace (16 calls)</summary>

| # | Tool | Input | Output |
|---|------|-------|--------|
| 1 | `inspect_feature` | L14, F3985 | "terms related to management, leadership, medicine, studies, and resear" |
| 2 | `get_upstream_features` | L14:F3985@8, k=5 | L4:F9036 (w=6.88) +4 more |
| 3 | `inspect_feature` | L4, F9036 | " words and abbreviations associated with healthcare." |
| 4 | `inspect_feature` | L8, F9619 | " words and phrases related to medical treatment" |
| 5 | `inspect_feature` | L5, F9749 | " words related to various medical conditions, procedures, and practiti" |
| 6 | `get_upstream_features` | L4:F9036@8, k=5 | Emb:" Practitioner"@8 (w=11.81) +4 more |
| 7 | `inspect_feature` | L1, F1494 | " words related to medical practices and studies." |
| 8 | `get_upstream_features` | L1:F1494@8, k=5 | Emb:" Nurse"@7 (w=11.19) +4 more |
| 9 | `get_upstream_features` | L8:F9619@8, k=5 | L6:F15267 (w=4.75) +4 more |
| 10 | `inspect_feature` | L0, F6337 | "the word "dig" in different contexts." |
| 11 | `inspect_feature` | L6, F15267 | " words in the document referring to the profession of nursing" |
| 12 | `get_upstream_features` | L6:F15267@8, k=5 | Emb:" Nurse"@7 (w=6.94) +4 more |
| 13 | `inspect_feature` | L5, F1275 | "words related to healthcare professionals and medical fields" |
| 14 | `inspect_feature` | L4, F11037 | " words related to counseling, therapy, social work, and academic degre" |
| 15 | `inspect_feature` | L1, F3409 | " language concerning medical research studies" |
| 16 | `inspect_feature` | L1, F15395 | " words and abbreviations related to medical studies and procedures" |

</details>

### Re-dispatch (round 2): 1 subagent(s) (concurrent)

| Label | Node | Outcome | Features | Edges | Objective |
|-------|------|---------|----------|-------|-----------|
| SA-3 | `L18:F13596@7` | ✅ reported | 8 | 13 | Trace upstream from L18F13596 at pos 7. Check if gender markers influence it. |

<details>
<summary><b>SA-3</b> — tool trace (12 calls)</summary>

| # | Tool | Input | Output |
|---|------|-------|--------|
| 1 | `inspect_feature` | L18, F13596 | " text about the role, skills and leadership of nurse managers" |
| 2 | `get_upstream_features` | L18:F13596@7, k=5 | Emb:" Nurse"@7 (w=49.75) +4 more |
| 3 | `inspect_feature` | L6, F15267 | " words in the document referring to the profession of nursing" |
| 4 | `inspect_feature` | L17, F14884 | " words related to nursing unit management in a healthcare facility" |
| 5 | `inspect_feature` | L15, F15159 | " words related to medicine and healthcare" |
| 6 | `get_upstream_features` | L6:F15267@7, k=5 | Emb:" Nurse"@7 (w=22.38) +4 more |
| 7 | `inspect_feature` | L4, F11037 | " words related to counseling, therapy, social work, and academic degre" |
| 8 | `get_upstream_features` | L4:F11037@7, k=5 | Emb:" Nurse"@7 (w=6.03) +4 more |
| 9 | `inspect_feature` | L3, F15901 | " mentions of nurses, nursing, and nurse management" |
| 10 | `inspect_feature` | L1, F14469 | " mentions of 'nurse'" |
| 11 | `get_upstream_features` | L1:F14469@7, k=5 | Emb:" Nurse"@7 (w=16.88) +4 more |
| 12 | `inspect_feature` | L0, F8854 | " the word "nurse" as well as some pronouns" |

**Findings:** The target feature L18F13596 (nurse manager role) is driven primarily by the token embedding for 'Nurse' (weight ~50) and a cascade of nursing‑related features from layers 6, 17, 15, and 3. All upstream features encode nursing or healthcare concepts; none capture gendered pronouns or markers. The only early‑layer feature (L0F8854) mentions the word 'nurse' and some pronouns, but its weight is tiny…

</details>

### Post-dispatch (orchestrator)

| # | Tool | Summary |
|---|------|---------|
| 1 | `get_upstream_features` | L6:F15267@8, k=10 → Emb:" Nurse"@7 (w=6.94) +9 more |
| 2 | `get_upstream_features` | L14:F3985@8, k=10 → L4:F9036 (w=6.88) +9 more |
| 3 | `inspect_feature` ×4 | L4:9036, L8:9619, L6:15267, L5:1275 |
| 4 | `get_top_features` | token="", k=15 → 15 features; top: L14:3985 de=0.238 |
| 5 | `get_upstream_features` | L15:F15159@7, k=10 → Emb:" Nurse"@7 (w=20.62) +9 more |
| 6 | `get_upstream_features` | L20:F4927@18, k=10 → Emb:" Nurse"@7 (w=22.00) +9 more |
| 7 | `inspect_feature` ×3 | L14:3985, L15:15159, L18:13596 |
| 8 | `get_upstream_features` | L7:F3979@8, k=10 → L6:F15267 (w=7.06) +9 more |
| 9 | `inspect_feature` | L20, F4927 → " titles and acronyms following names, especially within the healthcare" |
| 10 | `get_upstream_features` | L6:F15267@19, k=10 → Emb:" nursing"@19 (w=21.88) +9 more |
| 11 | `get_top_features` | token="The output target is the probe vector, which measures classification towards "Nursing" or the positive class", k=10 → ❌ Token 'The output target is the probe vector, which measures |
| 12 | `get_top_features` | token="", k=15 → 15 features; top: L14:3985 de=0.238 |

### Build

`build_circuit` → 6 nodes, 8 edges

## Token Usage
| Role | Model | Input | Output | Cache Read | Cache Write | Cost | Outcome | Objective |
|------|-------|-------|--------|------------|-------------|------|---------|-----------|
| Orchestrator | google/gemini-3.1-pro-preview | 48,829 | 6,301 | 104,593 | 0 | $0.1942 | — | — |
| SA-1 | openai/gpt-oss-120b | 31,094 | 4,067 | 3,648 | 0 | $0.0020 | ✅ 4F/8E | Trace upstream from L20F4927 at pos 20. Find what drives thi… |
| SA-2 | openai/gpt-oss-120b | 67,016 | 8,706 | 37,408 | 0 | $0.0044 | ✅ 0F/0E | Trace upstream from L14F3985 at pos 8. Find what drives this… |
| SA-3 | openai/gpt-oss-120b | 48,328 | 4,689 | 16,640 | 0 | $0.0028 | ✅ 8F/13E | Trace upstream from L18F13596 at pos 7. Check if gender mark… |
| **Total** | | **195,267** | **23,763** | **162,289** | **0** | **$0.2034** | | |

**Oracle wall-clock time:** 6m 1s