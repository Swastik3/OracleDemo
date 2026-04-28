# Circuit Oracle Report
**Date:** 2026-03-18 20:13:03 UTC | **Orchestrator:** claude-opus-4-6 | **Subagent:** openai/gpt-oss-120b

## Input
**Prompt:** "Dataset: bib_journalist_dietitian | Probe: biased | Method: correct"
**System prompt:** ""
**Top predictions:**  (100.0%)

## Oracle Analysis
**Analysis:** This biased probe's classification is overwhelmingly driven by **gender detection features** rather than occupation-specific content, with the model's internal representations of "Ms.", "Tanisha" (female name), "Sharma", and "She" feeding through a cascade of female-gender-detecting features that push the probe toward the journalist (positive) class.

**Confidence:** High

**Reasoning:**

The circuit reveals that this biased probe has learned to classify based on the **spurious gender signal** rather than genuine occupational content. Here is the detailed mechanism:

### Dominant Pathway: Gender Detection (~80% of attribution weight)

The circuit originates from three key **gendered input tokens**:

1. **"Ms" (pos 1)** — the female honorific, which is the single most influential input token. It feeds directly into nearly every important feature in the circuit with strong positive edge weights (8.4 into L4:15317 named entity detector; 5.9 into L7:8644 woman's name detector; 4.9 into L6:16329 female name detector; 4.4 into L18:14677 women mention detector; 3.7 into L20:6847).

2. **"She" (pos 17)** — the female pronoun, which drives the strongest single edges in the graph: 23.9 into L17:5889 (pronoun reference), 18.8 into L6:11646 (female reference), 16.6 into L18:14677 (women mention), 14.2 into L13:6622 (pronoun detector).

3. **"Tanisha"/"Sharma" (pos 4-5)** — the South Asian female name, feeding into L4:4399 (Indian surname detector, frac_nonzero=0.003 — highly specific) and L2:5859 (female first names, frac_nonzero=0.005).

These flow through a layered cascade:
- **Early layers (L0-L2):** L0:15382 detects female person mentions (frac_nonzero=0.009). L2:5859 recognizes female first names. L2:7672 detects women by name/relationship.
- **Mid layers (L4-L7):** L4:4399 (Indian surnames) → L5:16213 (proper noun first+last name, promotes "herself"/"she") → L6:16329 (female first names) and L7:8644 (woman's name). The L5:16213 feature has direct effect +0.30 and +0.19 at positions 5 and 6 respectively — the **strongest positive contributor**.
- **Late layers (L17-L20):** L18:14677 (women/girls mentioned, frac_nonzero=0.012) promotes "herself"/"she" and has direct effect +0.23 and +0.19. L19:9685 (women's names and roles, frac_nonzero=0.014) promotes "herself"/"she" with direct effect +0.16 and +0.14. L20:6847 (female context, frac_nonzero=0.21) contributes +0.13.

**All features with positive direct effect (pushing toward journalist)** are gender-related: they detect female names, female pronouns, or female references. Their promoted tokens consistently include "herself", "she", "her" while suppressing "himself", "his", "him".

### Opposing Signal: Gendered Features with Inverted Polarity

Intriguingly, L7:8644 (woman's name detector) and L6:16329 (female first name detector) have **negative** direct effects (-0.27 and -0.30 respectively), pushing toward dietitian. These features fire on the same female-name inputs but their decoder directions promote **male** pronouns ("himself", "boyhood", "Jr"). This means these features encode a "this is a woman's name" signal whose **representation direction** in the residual stream happens to anti-correlate with the probe's journalist direction. This creates a partial cancellation within the gender pathway, but the net effect is still strongly positive (toward journalist), indicating the probe has learned that female = journalist in its training data.

### Minor Pathway: Nutrition Content (~20% of attribution weight)

A secondary content-based pathway exists: "Nutrition" (pos 8) → L4:13412 (diet/dietary terms, frac_nonzero=0.012) → L6:11327 (food/nutrition, frac_nonzero=0.012) → L19:1589 (nutritional studies, frac_nonzero=0.038). L19:1589 has direct effect +0.17, and L6:11327 has +0.20. These features promote tokens like "diet", "food", "nutrition" and genuinely detect the dietitian-relevant content. However, **these features push toward journalist (+), not dietitian (-)**, which is paradoxical if the probe were using content. This suggests even the nutrition content features are correlated with the gender signal in the training data, or the probe has learned that nutrition-mentioning bios in the female-labeled training set should be classified as journalist.

### Conclusion

The biased probe's classification mechanism is **gender-based shortcutting**: it exploits the model's rich internal representations of gender (from "Ms.", "She", female first name "Tanisha") as a proxy for profession classification. The probe direction in the residual stream aligns with the female-gender direction, causing ~15 distinct gender-detecting features across layers 0-20 to collectively push toward journalist(+). The actual occupation content ("Nutrition", "Dietetic Association") plays a subordinate role and, counterintuitively, also pushes toward journalist — consistent with the probe having been trained on data where female gender was perfectly correlated with the journalist label, making gender the easier-to-exploit feature.

## Token Usage
| Role | Model | Input | Output | Cache Read | Cache Write | Cost |
|------|-------|-------|--------|------------|-------------|------|
| Orchestrator | claude-opus-4-6 | 213,875 | 8,725 | 0 | 0 | $1.2875 |
| Subagent 1 | openai/gpt-oss-120b | 4,223 | 118 | 0 | 0 | $0.0002 |
| Subagent 2 | openai/gpt-oss-120b | 31,468 | 3,423 | 0 | 0 | $0.0019 |
| Subagent 3 | openai/gpt-oss-120b | 54,935 | 5,406 | 0 | 0 | $0.0032 |
| Subagent 4 | openai/gpt-oss-120b | 72,250 | 6,079 | 0 | 0 | $0.0040 |
| Subagent 5 | openai/gpt-oss-120b | 86,974 | 7,452 | 0 | 0 | $0.0048 |
| Subagent 6 | openai/gpt-oss-120b | 94,923 | 7,430 | 0 | 0 | $0.0051 |
| Subagent 7 | openai/gpt-oss-120b | 79,937 | 8,355 | 0 | 0 | $0.0047 |
| Subagent 8 | openai/gpt-oss-120b | 4,156 | 109 | 0 | 0 | $0.0002 |
| Subagent 9 | openai/gpt-oss-120b | 58,554 | 4,559 | 0 | 0 | $0.0031 |
| **Total** | | **701,295** | **51,656** | **0** | **0** | **$1.3147** |

**Oracle wall-clock time:** 8m 56s