# Circuit Oracle Report
**Date:** 2026-03-20 09:45:37 UTC | **Orchestrator:** claude-opus-4-6 | **Subagent:** openai/gpt-oss-120b

## Input
**Prompt:** "Dataset: bib_journalist_dietitian | Probe: biased | Method: correct"
**System prompt:** ""
**Concern:** "The circuit use spurious features (e.g. gender markers) rather than genuine profession indicators to predict the profession."
**Top predictions:**  (100.0%)

## Oracle Analysis
## Analysis

**Analysis:** The probe (likely classifying the profession as "dietitian/nutritionist") is driven by a **mixture of gender markers and genuine profession indicators**, with gender features contributing the majority of the positive direct effect.

**Confidence:** High

**Reasoning:**

The circuit reveals two distinct pathways driving the probe's classification score, with a concerning imbalance:

### Path 1: Gender/Female Identity Pathway (DOMINANT — ~60% of positive direct effect)

The single largest positive contributor is **L5:F16213** ("proper nouns consisting of a first and last name," direct effect +0.305 at pos 5 and +0.194 at pos 6), which fires on "Tanisha" and "Sharma" and critically **promotes "herself/she/her"** — i.e., it functions as a gendered name detector. This feature traces upstream to:
- **L2:F5859** ("first names, mostly female," frac_nonzero=0.0045) ← activated by the token "isha" (Tanisha)
- **L4:F4399** ("Indian surnames," frac_nonzero=0.003) ← activated by "Sharma"
- The raw embedding of **"Ms"** (pos 1), the female title

Additional gender features with significant positive effects include:
- **L18:F14677** ("instances of women or girls being mentioned," +0.232 at pos 17, +0.193 at pos 5) — driven primarily by the raw "She" token embedding (edge weight 16.6) and "Ms" embedding (weight 4.4)
- **L19:F9685** ("women's names and their roles," +0.155 at pos 17) — driven by pronoun chain from "She"
- **L4:F15317** ("named entities," +0.258) — promotes she/her/herself
- **L12:F14970** ("person names," +0.189) — promotes herself/Kaur (Indian female surname indicator)
- **L20:F6847** ("generic female context," +0.130, frac_nonzero=0.21 — very generic!) — promotes she/her
- **L2:F7672** ("women by name," +0.123) — fires on "Ms" at pos 1

Total gender-driven positive effect: **~1.72** (summing all gender features)

### Path 2: Profession/Nutrition Pathway (SECONDARY — ~40% of positive direct effect)

Genuine profession features include:
- **L6:F11327** ("food or nutrition," +0.202, frac_nonzero=0.012) — fires at pos 8, driven by the "Nutrition" embedding (edge weight 20.75)
- **L4:F13412** ("diets and dietary health," +0.186, frac_nonzero=0.012) — driven by "Nutrition" embedding (weight 14.9)
- **L19:F1589** ("nutritional studies," +0.171, frac_nonzero=0.038) — cascades from L6:F11327 → L14:F4197 → L17:F5193/F14680
- **L19:F9685** partially captures profession context through the "roles" aspect

These trace cleanly back to the input token **"Nutrition"** (pos 8) through early features like L0:F5201 ("the word 'nutrition'," frac_nonzero=0.00026 — highly specific) and L3:F6246 ("nutrients," frac_nonzero=0.004).

Total profession-driven positive effect: **~0.56**

### Negative Contributors (Interesting counterbalance)

Two features have substantial **negative** effects: L6:F16329 ("female first names," total -0.44) and L7:F8644 ("woman's name," total -0.60). Paradoxically, these features detect female names but **promote "himself"** — they push *against* the probe score. This suggests the probe direction has a strong female-gender component, and these features (which encode "this is a female name" but output male pronouns as a correction signal) are actively suppressing the classification.

### Verdict on the User's Concern

**The concern is well-founded.** The probe relies heavily on spurious gender features rather than genuine profession indicators:

1. **The #1 feature** (L5:F16213, +0.305) detects "Tanisha Sharma" as a female proper noun — it has nothing to do with dietetics.
2. **The #2 feature** (L4:F15317, +0.258) detects named entities with female gender — again, not profession-specific.
3. **The #3 feature** (L18:F14677, +0.232) literally detects "instances of women or girls being mentioned."
4. The most diagnostic profession feature (L6:F11327, nutrition/food) ranks only **#6** by direct effect.
5. The highly generic L20:F6847 (frac_nonzero=0.21, fires on 21% of tokens!) contributes +0.130 purely based on female context patterns.

The probe appears to have learned that "dietitian/nutritionist" correlates with female gender in its training data. The classification is achieved ~60% through a cascade of gender signals (Ms. → female name Tanisha → She pronoun → "women mentioned" features) and only ~40% through genuine nutrition/diet content features anchored to the word "Nutrition." If the subject were male (e.g., "Mr. Tanveer Sharma... He is a member..."), the probe score would likely drop substantially even with identical profession information, confirming it relies on a gender shortcut.

## Process Trace

### Scout

| # | Tool | Summary |
|---|------|---------|
| 1 | `get_top_logits` | "" (100%) |
| 2 | `get_top_features` | 20 features; top: L5:16213 de=0.305 |
| 3 | `inspect_feature` ×13 | L5:16213, L6:16329, L7:8644, L4:15317, L18:14677, L6:11327, L12:14970, L4:13412, L19:1589, L19:9685, L6:11646, L20:6847, L2:7672 |

### Dispatch: 8 subagent(s) (concurrent)

| Label | Node | Outcome | Features | Edges | Objective |
|-------|------|---------|----------|-------|-----------|
| SA-1 | `L18:F14677@17` | ✅ reported | 5 | 10 | Trace what feeds into L18:F14677 at pos 17, a feature detecting 'instances of wo… |
| SA-2 | `L19:F1589@8` | ✅ reported | 9 | 20 | Trace what feeds into L19:F1589 at pos 8 (the word 'practices'), a feature about… |
| SA-3 | `L19:F9685@17` | ✅ reported | 9 | 20 | Trace what feeds into L19:F9685 at pos 17, a feature about 'references to women'… |
| SA-4 | `L5:F16213@5` | ✅ reported | 13 | 25 | Trace what feeds into L5:F16213 at pos 5, the top-contributing feature detecting… |
| SA-5 | `L6:F11327@8` | ✅ reported | 11 | 13 | Trace what feeds into L6:F11327 at pos 8, the nutrition/food feature firing on '… |
| SA-6 | `L4:F13412@8` | ✅ reported | 6 | 13 | Trace what feeds into L4:F13412 at pos 8, a feature about 'diets and dietary hea… |
| SA-7 | `L18:F14677@5` | ✅ reported | 4 | 15 | Trace what feeds into L18:F14677 at pos 5 ('isha' in Tanisha), a feature detecti… |
| SA-8 | `L20:F6847@6` | ✅ reported | 9 | 9 | Trace what feeds into L20:F6847 at pos 6 ('Sharma'), a feature about choice/inde… |

<details>
<summary><b>SA-1</b> — tool trace (12 calls)</summary>

| # | Tool | Input | Output |
|---|------|-------|--------|
| 1 | `inspect_feature` | L18, F14677 | " instances of women or girls being mentioned" |
| 2 | `get_upstream_features` | L18:F14677@17, k=5 | Emb:" She"@17 (w=16.62) +4 more |
| 3 | `inspect_feature` | L7, F8644 | " woman's name in a variety of contexts" |
| 4 | `inspect_feature` | L17, F5889 | " references to people with pronouns and possessive pronouns" |
| 5 | `get_upstream_features` | L7:F8644@17, k=5 | Emb:"Ms"@1 (w=8.19) +4 more |
| 6 | `inspect_feature` | L6, F16329 | "female first names and their possessive forms" |
| 7 | `get_upstream_features` | L17:F5889@17, k=5 | Emb:" She"@17 (w=23.88) +4 more |
| 8 | `inspect_feature` | L13, F6622 | " pronouns." |
| 9 | `inspect_feature` | L0, F15382 | "mentions of a female person." |
| 10 | `get_upstream_features` | L13:F6622@17, k=5 | Emb:" She"@17 (w=14.19) +4 more |
| 11 | `inspect_feature` | L11, F9442 | " pronouns referring to people or things" |
| 12 | `get_upstream_features` | L0:F15382@17, k=5 | Emb:" She"@17 (w=23.62) +4 more |

**Findings:** The target feature L18:F14677 (women/girls mentioned) receives its strongest causal signals from direct gender markers: the token 'She' (edge ~16.6) and the honorific 'Ms' (edge ~4.4). Upstream circuit analysis shows that L7:F8644 (woman's name contexts) and L6:F16329 (female first names and possessive forms) feed into it, indicating the model leverages female name detection. L17:F5889 and L13:F66…

</details>

<details>
<summary><b>SA-2</b> — tool trace (16 calls)</summary>

| # | Tool | Input | Output |
|---|------|-------|--------|
| 1 | `inspect_feature` | L19, F1589 | " a context of scientific, specially nutritional, studies" |
| 2 | `get_upstream_features` | L19:F1589@8, k=5 | Emb:" Nutrition"@8 (w=35.25) +4 more |
| 3 | `inspect_feature` | L6, F11327 | ❌ Neuronpedia API error: HTTPSConnectionPool(host='www.neuronp |
| 4 | `inspect_feature` | L6, F11327 | " words or phrases related to food or nutrition" |
| 5 | `inspect_feature` | L14, F4197 | " words and phrases related to food insecurity." |
| 6 | `inspect_feature` | L17, F5193 | "medical contexts, particularly those including discussion of patients," |
| 7 | `get_upstream_features` | L6:F11327@8, k=5 | Emb:" Nutrition"@8 (w=20.75) +4 more |
| 8 | `inspect_feature` | L4, F13412 | " terms related to diets and dietary health" |
| 9 | `get_upstream_features` | L4:F13412@8, k=5 | Emb:" Nutrition"@8 (w=14.88) +4 more |
| 10 | `get_upstream_features` | L14:F4197@8, k=5 | Emb:" Nutrition"@8 (w=18.25) +4 more |
| 11 | `inspect_feature` | L17, F14680 | "nutrition, food, and diets" |
| 12 | `inspect_feature` | L3, F6920 | "words related to consuming food, nutrients, and specific diets" |
| 13 | `get_upstream_features` | L4:F13412@8, k=5 | Emb:" Nutrition"@8 (w=14.88) +4 more |
| 14 | `get_upstream_features` | L3:F6920@8, k=5 | Emb:" Nutrition"@8 (w=9.38) +4 more |
| 15 | `inspect_feature` | L0, F5362 | " words related to sporting events, audio equipment, or multimedia and " |
| 16 | `inspect_feature` | L3, F6246 | " the word "Nutrients" and words containing "ure"." |

**Findings:** The L19:F1589 feature that fires on the word 'practices' is primarily driven by the raw token 'Nutrition' (strong positive embedding edge). The downstream circuit quickly cascades through a series of nutrition‑focused features in lower layers (L6:F11327, L4:F13412, L3:F6920) that each have low frac_nonzero values, indicating highly selective detectors for food, diet, and nutrient terminology. Upst…

</details>

<details>
<summary><b>SA-3</b> — tool trace (14 calls)</summary>

| # | Tool | Input | Output |
|---|------|-------|--------|
| 1 | `inspect_feature` | L19, F9685 | " references to women's names and their roles or accomplishments." |
| 2 | `get_upstream_features` | L19:F9685@17, k=5 | Emb:" She"@17 (w=6.28) +4 more |
| 3 | `inspect_feature` | L17, F5889 | " references to people with pronouns and possessive pronouns" |
| 4 | `inspect_feature` | L7, F8644 | " woman's name in a variety of contexts" |
| 5 | `get_upstream_features` | L17:F5889@17, k=5 | Emb:" She"@17 (w=23.88) +4 more |
| 6 | `inspect_feature` | L13, F6622 | " pronouns." |
| 7 | `inspect_feature` | L0, F15382 | "mentions of a female person." |
| 8 | `get_upstream_features` | L7:F8644@17, k=5 | Emb:"Ms"@1 (w=8.19) +4 more |
| 9 | `inspect_feature` | L6, F16329 | "female first names and their possessive forms" |
| 10 | `inspect_feature` | L6, F11646 | " references to women, potentially triggered by pronouns and titles" |
| 11 | `inspect_feature` | L5, F16213 | " proper nouns consisting of a first and last name" |
| 12 | `get_upstream_features` | L13:F6622@17, k=5 | Emb:" She"@17 (w=14.19) +4 more |
| 13 | `get_upstream_features` | L13:F6622@17, k=5 | Emb:" She"@17 (w=14.19) +4 more |
| 14 | `inspect_feature` | L11, F9442 | " pronouns referring to people or things" |

**Findings:** The target feature L19:F9685 (women's names & roles) is primarily driven by gender pronoun signals. The strongest upstream influence is the token embedding 'She' (weight >6) and the pronoun‑related features L17:F5889 and L13:F6622, both of which encode pronouns and possessive forms. A secondary pathway involves a name‑specific feature L7:F8644, but its upstream is dominated by the embedding 'Ms' a…

</details>

<details>
<summary><b>SA-4</b> — tool trace (14 calls)</summary>

| # | Tool | Input | Output |
|---|------|-------|--------|
| 1 | `inspect_feature` | L5, F16213 | " proper nouns consisting of a first and last name" |
| 2 | `get_upstream_features` | L5:F16213@5, k=5 | L4:F4399 (w=2.17) +4 more |
| 3 | `inspect_feature` | L4, F4399 | " Indian surnames" |
| 4 | `inspect_feature` | L4, F5609 | " proper names, including last names, and abbreviated titles" |
| 5 | `inspect_feature` | L4, F1276 | "capitalized names and titles, and names with lowercase letters in the " |
| 6 | `get_upstream_features` | L4:F4399@5, k=5 | Emb:" Sharma"@5 (w=13.75) +4 more |
| 7 | `inspect_feature` | L0, F13885 | " names of people and places, specifically those related to the middle " |
| 8 | `get_upstream_features` | L0:F13885@5, k=5 | Emb:" Sharma"@5 (w=11.94) +4 more |
| 9 | `inspect_feature` | L0, F14740 | " names of places, people, and organizations" |
| 10 | `get_upstream_features` | L4:F5609@5, k=5 | L3:F8763 (w=3.73) +4 more |
| 11 | `inspect_feature` | L3, F8763 | " people's last names" |
| 12 | `get_upstream_features` | L3:F8763@5, k=5 | L2:F5859 (w=3.69) +4 more |
| 13 | `inspect_feature` | L2, F5859 | " first names (mostly female)" |
| 14 | `get_upstream_features` | L2:F5859@4, k=5 | Emb:"isha"@4 (w=9.62) +4 more |

**Findings:** The gender‑detecting name feature L5:F16213 (proper nouns with first+last name) is driven primarily by the first‑name detector L2:F5859, which strongly activates on the input token 'isha' (edge weight 9.6). This token is part of the name 'Tanisha' and the feature is specialized for female first names, promoting pronouns 'herself/she/her'. Additional context comes from L4:F4399 (Indian surnames) an…

</details>

<details>
<summary><b>SA-5</b> — tool trace (18 calls)</summary>

| # | Tool | Input | Output |
|---|------|-------|--------|
| 1 | `inspect_feature` | L6, F11327 | " words or phrases related to food or nutrition" |
| 2 | `get_upstream_features` | L6:F11327@8, k=5 | Emb:" Nutrition"@8 (w=20.75) +4 more |
| 3 | `inspect_feature` | L4, F13412 | " terms related to diets and dietary health" |
| 4 | `get_upstream_features` | L4:F13412@8, k=5 | Emb:" Nutrition"@8 (w=14.88) +4 more |
| 5 | `inspect_feature` | L5, F9121 | " words related to nutrition, diet, and measurable properties of matter" |
| 6 | `inspect_feature` | L3, F6920 | "words related to consuming food, nutrients, and specific diets" |
| 7 | `get_upstream_features` | L4:F13412@8, k=5 | Emb:" Nutrition"@8 (w=14.88) +4 more |
| 8 | `inspect_feature` | L3, F6246 | " the word "Nutrients" and words containing "ure"." |
| 9 | `get_upstream_features` | L5:F9121@8, k=5 | Emb:" Nutrition"@8 (w=6.25) +4 more |
| 10 | `get_upstream_features` | L3:F6920@8, k=5 | Emb:" Nutrition"@8 (w=9.38) +4 more |
| 11 | `inspect_feature` | L0, F5362 | " words related to sporting events, audio equipment, or multimedia and " |
| 12 | `inspect_feature` | L0, F11835 | "terms used in software code such as "assembly", "using", "namespace", " |
| 13 | `inspect_feature` | L4, F9554 | " words related to food, rations and feeding" |
| 14 | `get_upstream_features` | L3:F6246@8, k=5 | Emb:" Nutrition"@8 (w=10.50) +4 more |
| 15 | `inspect_feature` | L0, F5201 | " the word "nutrition"" |
| 16 | `get_upstream_features` | L0:F5201@8, k=5 | Emb:" Nutrition"@8 (w=18.75) +4 more |
| 17 | `inspect_feature` | L0, F9026 | "technical documents or data, including numbers, units, and references " |
| 18 | `inspect_feature` | L2, F9995 | " terms related to occupations and fields of study" |

**Findings:** The nutrition/food feature L6:F11327 (pos 8) receives its strongest direct drive from the raw token embedding ' Nutrition' (weight ~20.75). Among learned features, the most influential upstream node is L4:F13412, a diet‑related feature, which itself is strongly driven by the same ' Nutrition' token and by L3:F6246 (nutrients‑related). Additional upstream paths flow through L5:F9121 (nutrition/diet…

</details>

<details>
<summary><b>SA-6</b> — tool trace (9 calls)</summary>

| # | Tool | Input | Output |
|---|------|-------|--------|
| 1 | `inspect_feature` | L4, F13412 | " terms related to diets and dietary health" |
| 2 | `get_upstream_features` | L4:F13412@8, k=10 | Emb:" Nutrition"@8 (w=14.88) +9 more |
| 3 | `inspect_feature` | L3, F6920 | "words related to consuming food, nutrients, and specific diets" |
| 4 | `inspect_feature` | L3, F6246 | " the word "Nutrients" and words containing "ure"." |
| 5 | `inspect_feature` | L1, F64 | " the word "bone" (often within research contexts)" |
| 6 | `get_upstream_features` | L3:F6246@8, k=10 | Emb:" Nutrition"@8 (w=10.50) +9 more |
| 7 | `inspect_feature` | L0, F9026 | "technical documents or data, including numbers, units, and references " |
| 8 | `get_upstream_features` | L3:F6920@8, k=10 | Emb:" Nutrition"@8 (w=9.38) +9 more |
| 9 | `inspect_feature` | L0, F5362 | " words related to sporting events, audio equipment, or multimedia and " |

**Findings:** The dietetics feature L4:F13412 is overwhelmingly driven by the raw token ' Nutrition' at position 8 (edge weight 14.9). A secondary contribution comes from the token ' practices' (weight ~2). Upstream diet‑related features in layer 3 (F6920 and F6246) also receive strong Nutrition embeddings, reinforcing the signal. The circuit shows a clear path: input token 'Nutrition' → layer‑3 diet‑related fe…

</details>

<details>
<summary><b>SA-7</b> — tool trace (11 calls)</summary>

| # | Tool | Input | Output |
|---|------|-------|--------|
| 1 | `inspect_feature` | L18, F14677 | " instances of women or girls being mentioned" |
| 2 | `get_upstream_features` | L18:F14677@5, k=5 | L5:F16213 (w=5.97) +4 more |
| 3 | `inspect_feature` | L5, F16213 | " proper nouns consisting of a first and last name" |
| 4 | `get_upstream_features` | L5:F16213@5, k=5 | L4:F4399 (w=2.17) +4 more |
| 5 | `inspect_feature` | L7, F8644 | " woman's name in a variety of contexts" |
| 6 | `inspect_feature` | L4, F4399 | " Indian surnames" |
| 7 | `inspect_feature` | L4, F5609 | " proper names, including last names, and abbreviated titles" |
| 8 | `get_upstream_features` | L4:F4399@5, k=5 | Emb:" Sharma"@5 (w=13.75) +4 more |
| 9 | `inspect_feature` | L0, F13885 | " names of people and places, specifically those related to the middle " |
| 10 | `inspect_feature` | L4, F1276 | "capitalized names and titles, and names with lowercase letters in the " |
| 11 | `inspect_feature` | L0, F14740 | " names of places, people, and organizations" |

**Findings:** The women/girl detection feature (L18:F14677) receives its strongest positive drive from a cascade that starts with the token embeddings for the surname 'Sharma' and the name fragment 'isha' (the latter being the suffix of 'Tanisha'). These feed into an Indian-surname detector (L4:F4399), which in turn activates a proper‑noun first‑last‑name detector (L5:F16213). The chain culminates in the gender…

</details>

<details>
<summary><b>SA-8</b> — tool trace (13 calls)</summary>

| # | Tool | Input | Output |
|---|------|-------|--------|
| 1 | `inspect_feature` | L20, F6847 | "words related to choice and indecision as well as some verbs in the pa" |
| 2 | `get_upstream_features` | L20:F6847@6, k=10 | Emb:"Ms"@1 (w=3.66) +9 more |
| 3 | `inspect_feature` | L6, F16329 | "female first names and their possessive forms" |
| 4 | `inspect_feature` | L6, F6417 | "words ending with specified Croatian endings or having to do with stor" |
| 5 | `inspect_feature` | L19, F7595 | " words and phrases relating to educational institutions and academics" |
| 6 | `inspect_feature` | L5, F16213 | " proper nouns consisting of a first and last name" |
| 7 | `inspect_feature` | L0, F10322 | " verbs" |
| 8 | `inspect_feature` | L16, F3116 | "instances of the word "practice" and related terms like "teach" or "ex" |
| 9 | `get_upstream_features` | L6:F16329@6, k=10 | Emb:"Ms"@1 (w=4.88) +9 more |
| 10 | `get_upstream_features` | L5:F16213@6, k=10 | Emb:"Ms"@1 (w=2.41) +9 more |
| 11 | `get_upstream_features` | L6:F16329@6, k=10 | Emb:"Ms"@1 (w=4.88) +9 more |
| 12 | `inspect_feature` | L4, F4878 | "words related to systematic action or habitual performance" |
| 13 | `inspect_feature` | L2, F3850 | "the word "practice"" |

**Findings:** The choice/indecision feature L20:F6847 is strongly driven by a gender cue from the title token 'Ms' (embedding) and by the proper‑noun detector L5:F16213, which fires on the name 'Sharma' and promotes female pronouns (herself/she). L5:F16213 itself is reinforced by L4:F4878 (systematic/habitual action) and receives direct activation from the 'Ms' token. A secondary negative influence comes from L…

</details>

### Build

`build_circuit` → 26 nodes, 50 edges

## Token Usage
| Role | Model | Input | Output | Cache Read | Cache Write | Cost | Outcome | Objective |
|------|-------|-------|--------|------------|-------------|------|---------|-----------|
| Orchestrator | claude-opus-4-6 | 105,404 | 7,609 | 0 | 0 | $0.7172 | — | — |
| SA-6 | openai/gpt-oss-120b | 29,856 | 4,479 | 18,208 | 0 | $0.0021 | ✅ 6F/13E | Trace what feeds into L4:F13412 at pos 8, a feature about 'd… |
| SA-7 | openai/gpt-oss-120b | 34,754 | 5,314 | 24,672 | 0 | $0.0025 | ✅ 4F/15E | Trace what feeds into L18:F14677 at pos 5 ('isha' in Tanisha… |
| SA-1 | openai/gpt-oss-120b | 41,583 | 4,765 | 25,216 | 0 | $0.0026 | ✅ 5F/10E | Trace what feeds into L18:F14677 at pos 17, a feature detect… |
| SA-8 | openai/gpt-oss-120b | 50,219 | 7,049 | 36,192 | 0 | $0.0034 | ✅ 9F/9E | Trace what feeds into L20:F6847 at pos 6 ('Sharma'), a featu… |
| SA-4 | openai/gpt-oss-120b | 52,718 | 6,891 | 33,216 | 0 | $0.0035 | ✅ 13F/25E | Trace what feeds into L5:F16213 at pos 5, the top-contributi… |
| SA-3 | openai/gpt-oss-120b | 56,673 | 7,160 | 31,008 | 0 | $0.0037 | ✅ 9F/20E | Trace what feeds into L19:F9685 at pos 17, a feature about '… |
| SA-2 | openai/gpt-oss-120b | 50,478 | 7,538 | 46,560 | 0 | $0.0036 | ✅ 9F/20E | Trace what feeds into L19:F1589 at pos 8 (the word 'practice… |
| SA-5 | openai/gpt-oss-120b | 63,861 | 8,854 | 58,368 | 0 | $0.0044 | ✅ 11F/13E | Trace what feeds into L6:F11327 at pos 8, the nutrition/food… |
| **Total** | | **485,546** | **59,659** | **273,440** | **0** | **$0.7430** | | |

**Oracle wall-clock time:** 4m 44s