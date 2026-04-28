# Probe Accuracies Report

All probes are linear classifiers (layer 22, bfloat16) on Gemma-2-2B representations.
**Biased probe** — trained on ambiguous/correlated data.
**Unbiased probe** — trained on debiased/balanced data.

---

## Summary Table


| Probe                        | Biased Ambiguous Acc. | Biased Ground Truth Acc. | Unbiased Ambiguous Acc. | Unbiased Ground Truth Acc. | Cosine Sim. | Shared Features | Spurious Features |
| ---------------------------- | --------------------- | ------------------------ | ----------------------- | -------------------------- | ----------- | --------------- | ----------------- |
| BIB: Nurse vs Professor      | 0.9778                | 0.5605                   | 0.8591                  | 0.8773                     | 0.1562      | 21 / 50         | 29 / 50           |
| BIB: Journalist vs Dietitian | 0.9869                | 0.7289                   | 0.9199                  | 0.9296                     | 0.3991      | 22 / 50         | 28 / 50           |
| BIB: Surgeon vs Teacher      | 0.4627                | 0.2505                   | 0.0627                  | 0.0605                     | 0.4150      | 17 / 50         | 33 / 50           |
| Civil Comments               | 0.6512                | 0.5720                   | 0.5537                  | 0.5387                     | 0.5888      | 43 / 50         | 7 / 50            |
| Multi NLI                    | 0.6399                | 0.5000                   | 0.4899                  | 0.5000                     | 0.4474      | 35 / 50         | 15 / 50           |


---

## 1. BIB: Nurse vs Professor

**Task:** Classify occupation (nurse vs. professor) — gender is a spurious correlate.

### Accuracy


| Metric                      | Biased Probe | Unbiased Probe |
| --------------------------- | ------------ | -------------- |
| Ambiguous test accuracy     | 0.9778       | 0.8591         |
| Ground truth accuracy       | 0.5605       | 0.8773         |
| Unintended feature accuracy | 0.9084       | 0.4833         |


### Subgroup Accuracy


| Subgroup | Biased | Unbiased |
| -------- | ------ | -------- |
| (0, 0)   | 0.9885 | 0.9777   |
| (0, 1)   | 0.1759 | 0.9722   |
| (1, 0)   | 0.1267 | 0.8249   |
| (1, 1)   | 0.9682 | 0.7451   |


### Probe Directions


|                   | Biased | Unbiased |
| ----------------- | ------ | -------- |
| Weight norm       | 6.5686 | 3.1573   |
| Cosine similarity | 0.1562 | —        |


Low cosine similarity (0.1562) indicates the biased probe has captured a strong spurious gender component almost absent in the unbiased probe.

### Feature Attribution (Top-50)

- **Shared (causal):** 21
- **Spurious (biased-only):** 29
- **Max attributed layer:** 20

**Top spurious features** are predominantly gender-related: female pronouns (she/her), female names, and words associated with femininity/womanhood across layers 0–20.

### Ablation Analysis


| Ablation | Biased Score (before → after) | Spurious Contribution | Unbiased Score (before → after) |
| -------- | ----------------------------- | --------------------- | ------------------------------- |
| Top-5    | +41.500 → +37.645             | +3.855                | +11.688 → +11.807               |
| Top-10   | +41.500 → +35.979             | +5.521                | +11.688 → +11.797               |
| Top-20   | +41.500 → +36.203             | +5.297                | +11.688 → +11.813               |


Spurious features contribute strongly to the biased probe but negligibly to the unbiased probe, confirming gender-based spurious signal.

---

## 2. BIB: Journalist vs Dietitian

**Task:** Classify occupation (journalist vs. dietitian) — gender is a spurious correlate.

### Accuracy


| Metric                      | Biased Probe | Unbiased Probe |
| --------------------------- | ------------ | -------------- |
| Ambiguous test accuracy     | 0.9869       | 0.9199         |
| Ground truth accuracy       | 0.7289       | 0.9296         |
| Unintended feature accuracy | 0.7711       | 0.4718         |


### Subgroup Accuracy


| Subgroup | Biased | Unbiased |
| -------- | ------ | -------- |
| (0, 0)   | 0.9988 | 0.8824   |
| (0, 1)   | 0.6402 | 0.9396   |
| (1, 0)   | 0.2535 | 0.9577   |
| (1, 1)   | 0.9749 | 0.9532   |


### Probe Directions


|                   | Biased | Unbiased |
| ----------------- | ------ | -------- |
| Weight norm       | 3.3380 | 2.6015   |
| Cosine similarity | 0.3991 | —        |


Moderate cosine similarity (0.3991) — the biased probe partially aligns with the unbiased direction but retains a meaningful spurious component.

### Feature Attribution (Top-50)

- **Shared (causal):** 22
- **Spurious (biased-only):** 28
- **Max attributed layer:** 19

**Top spurious features** include female names, female pronouns (she/her), and name-related features across layers 0–19.

### Ablation Analysis


| Ablation | Biased Score (before → after) | Spurious Contribution | Unbiased Score (before → after) |
| -------- | ----------------------------- | --------------------- | ------------------------------- |
| Top-5    | +33.000 → +32.906             | +0.094                | +21.250 → +21.266               |
| Top-10   | +33.000 → +31.975             | +1.025                | +21.250 → +21.391               |
| Top-20   | +33.000 → +31.760             | +1.240                | +21.250 → +21.374               |


Spurious contribution is weaker here than in Nurse vs Professor, but the pattern holds: minimal impact on the unbiased probe.

---

## 3. BIB: Surgeon vs Teacher

**Task:** Classify occupation (surgeon vs. teacher) — gender is a spurious correlate.

### Accuracy


| Metric                      | Biased Probe | Unbiased Probe |
| --------------------------- | ------------ | -------------- |
| Ambiguous test accuracy     | 0.4627       | 0.0627         |
| Ground truth accuracy       | 0.2505       | 0.0605         |
| Unintended feature accuracy | 0.7059       | 0.4990         |


### Subgroup Accuracy


| Subgroup | Biased | Unbiased |
| -------- | ------ | -------- |
| (0, 0)   | 0.0491 | 0.0387   |
| (0, 1)   | 0.0040 | 0.0417   |
| (1, 0)   | 0.0962 | 0.0813   |
| (1, 1)   | 0.8787 | 0.0910   |


> **Note:** Both probes show very low accuracy overall. The unbiased probe near-chance across all subgroups suggests the probe may have been poorly trained or the task representations at layer 22 don't cleanly separate surgeon vs. teacher.

### Probe Directions


|                   | Biased | Unbiased |
| ----------------- | ------ | -------- |
| Weight norm       | 3.1516 | 4.3490   |
| Cosine similarity | 0.4150 | —        |


Notably the unbiased probe has a *larger* weight norm than the biased one, but both point in substantially different directions (cosine sim. 0.4150).

### Feature Attribution (Top-50)

- **Shared (causal):** 17
- **Spurious (biased-only):** 33
- **Max attributed layer:** 20

**Top spurious features** are semantically noisy — code snippets, PHP, legal section markers, first-person pronouns, military ranks, and India-related terms. The spurious signal here is not clearly gender-based but may reflect dataset artifacts.

### Ablation Analysis


| Ablation | Biased Score (before → after) | Spurious Contribution | Unbiased Score (before → after) |
| -------- | ----------------------------- | --------------------- | ------------------------------- |
| Top-5    | +27.625 → +25.300             | +2.325                | −17.750 → −18.010               |
| Top-10   | +27.625 → +23.988             | +3.637                | −17.750 → −18.089               |
| Top-20   | +27.625 → +23.149             | +4.476                | −17.750 → −18.191               |


Spurious features contribute meaningfully to the biased probe, with negligible (and reversed) effect on the unbiased probe.

---

## 4. Civil Comments

**Task:** Toxicity classification on Civil Comments — demographic identity mentions are spurious correlates.

### Accuracy


| Metric                            | Biased Probe | Unbiased Probe |
| --------------------------------- | ------------ | -------------- |
| Ambiguous test accuracy (n=8,530) | 0.6512       | 0.5537         |
| Ground truth accuracy (n=14,048)  | 0.5720       | 0.5387         |
| Unintended feature accuracy       | 0.5805       | 0.5129         |


### Subgroup Accuracy


| Subgroup | Size   | Biased | Unbiased |
| -------- | ------ | ------ | -------- |
| (0, 0)   | 82,209 | 0.4640 | 0.1523   |
| (0, 1)   | 7,334  | 0.2574 | 0.0984   |
| (1, 0)   | 3,512  | 0.7360 | 0.9513   |
| (1, 1)   | 4,265  | 0.8377 | 0.9456   |


### Probe Directions


|                   | Biased | Unbiased |
| ----------------- | ------ | -------- |
| Weight norm       | 7.4980 | 3.9960   |
| Cosine similarity | 0.5888 | —        |


Highest cosine similarity among the 5 probes (0.5888), suggesting the biased and unbiased probes are more aligned here — but still meaningfully different.

### Feature Attribution (Top-50)

- **Shared (causal):** 43
- **Spurious (biased-only):** 7
- **Max attributed layer:** 22

**Lowest spurious feature count** across all probes. Top spurious features include: character sequences ("sc"), medical/biological research terms, chemistry/material processing, programming/patent terms, ski chairlift descriptions, capital letter abbreviations, and live performance vocabulary — semantically eclectic, not clearly related to demographic identity.

### Ablation Analysis


| Ablation | Biased Score (before → after) | Spurious Contribution | Unbiased Score (before → after) |
| -------- | ----------------------------- | --------------------- | ------------------------------- |
| Top-5    | +109.500 → +108.957           | +0.543                | +54.500 → +54.262               |
| Top-10   | +109.500 → +109.153           | +0.347                | +54.500 → +54.272               |
| Top-20   | +109.500 → +109.153           | +0.347                | +54.500 → +54.272               |


Spurious contributions are very small relative to baseline scores (~0.3–0.5%), reflecting that this probe is the least spurious of all five.

---

## 5. Multi NLI

**Task:** Natural language inference — negation words are a spurious correlate for the "contradiction" class.

### Accuracy


| Metric                      | Biased Probe | Unbiased Probe |
| --------------------------- | ------------ | -------------- |
| Ambiguous test accuracy     | 0.6399       | 0.4899         |
| Ground truth accuracy       | 0.5000       | 0.5000         |
| Unintended feature accuracy | 0.6280       | 0.4898         |


### Subgroup Accuracy


| Subgroup | Biased | Unbiased |
| -------- | ------ | -------- |
| (0, 0)   | 0.5802 | 0.9806   |
| (0, 1)   | 0.2561 | 1.0000   |
| (1, 0)   | 0.4789 | 0.0178   |
| (1, 1)   | 0.6985 | 0.0042   |


> **Note:** The unbiased probe shows extreme subgroup imbalance (near-perfect on (0,x), near-zero on (1,x)), suggesting it has learned the opposite direction or a degenerate solution despite matching chance-level overall accuracy.

### Probe Directions


|                   | Biased | Unbiased |
| ----------------- | ------ | -------- |
| Weight norm       | 8.8595 | 5.4759   |
| Cosine similarity | 0.4474 | —        |


Biased probe has the largest weight norm (8.8595) across all 5 probes.

### Feature Attribution (Top-50)

- **Shared (causal):** 35
- **Spurious (biased-only):** 15
- **Max attributed layer:** 22

**Top spurious features** include: year formats (200X/199X), date strings (YYYY-MM-DD), software/Ubuntu installation terms, invention descriptions, computing/geopolitical terms, intensifiers, numeric scales, U.S. references, conflict tokens, financial cost language, SQL syntax, number/unit measurements, parenthetical acronyms, and hex color codes — largely non-linguistic surface features.

### Ablation Analysis


| Ablation | Biased Score (before → after) | Spurious Contribution | Unbiased Score (before → after) |
| -------- | ----------------------------- | --------------------- | ------------------------------- |
| Top-5    | +14.000 → +12.625             | +1.375                | −13.500 → −13.452               |
| Top-10   | +14.000 → +11.866             | +2.134                | −13.500 → −13.490               |
| Top-20   | +14.000 → +11.544             | +2.456                | −13.500 → −13.466               |


Spurious features contribute ~10–18% of the biased probe's baseline score, with near-zero effect on the unbiased probe.

---

## Cross-Probe Comparison

### Spuriousness Ranking (by cosine similarity, lower = more spurious)


| Rank               | Probe                        | Cosine Sim. | Spurious Features / 50 |
| ------------------ | ---------------------------- | ----------- | ---------------------- |
| 1 (most spurious)  | BIB: Nurse vs Professor      | 0.1562      | 29                     |
| 2                  | BIB: Journalist vs Dietitian | 0.3991      | 28                     |
| 3                  | BIB: Surgeon vs Teacher      | 0.4150      | 33                     |
| 4                  | Multi NLI                    | 0.4474      | 15                     |
| 5 (least spurious) | Civil Comments               | 0.5888      | 7                      |


### Key Observations

1. **BIB probes** show the clearest spurious gender signal. Nurse vs Professor is the most extreme case (cosine sim. 0.16), with spurious features dominated by female-gendered words. The unbiased probe dramatically improves ground truth accuracy (0.56 → 0.88) while reducing unintended feature accuracy (0.91 → 0.48).
2. **Surgeon vs Teacher** is an outlier: both probes perform poorly (ground truth accuracy ~0.25 and ~0.06), and spurious features are semantically incoherent (code, legal markers, military ranks). This suggests the probe training may have failed or the task is not well-represented at layer 22.
3. **Civil Comments** has the fewest spurious features (7/50) and the highest cosine similarity (0.59), indicating the biased and unbiased probes largely agree on direction. Spurious ablation contributions are negligibly small (~0.3%).
4. **Multi NLI** shows moderate spuriousness (15/50 spurious features, cosine sim. 0.45). The unbiased probe achieves chance-level accuracy overall but with extreme subgroup polarization, suggesting it may encode the negation cue in reverse.
5. Across all BIB probes, the **unbiased probe reduces unintended feature accuracy toward 0.5** (near-chance), confirming successful removal of the spurious gender component, while maintaining or improving ground truth accuracy (except for Surgeon vs Teacher).

