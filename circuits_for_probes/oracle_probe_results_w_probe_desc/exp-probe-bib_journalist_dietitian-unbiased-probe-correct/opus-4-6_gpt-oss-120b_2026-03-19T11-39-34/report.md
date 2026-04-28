# Circuit Oracle Report

**Date:** 2026-03-19 11:39:34 UTC | **Orchestrator:** claude-opus-4-6 | **Subagent:** openai/gpt-oss-120b

## Input

**Prompt:** "Dataset: bib_journalist_dietitian | Probe: unbiased | Method: correct"
**System prompt:** ""
**Top predictions:**  (100.0%)

## Oracle Analysis

**Analysis:** The probe classifies this bio as **dietitian** (positive class) based on a deep, multi-layered cascade of nutrition/diet-specific features that are overwhelmingly triggered by the input tokens "Nutrition" (positions 8 and 22) and "Die[tetic]" (position 28).

**Confidence:** High

**Reasoning:**

The circuit reveals a remarkably coherent mechanism: the unbiased probe's classification is driven almost entirely by **nutrition/diet domain vocabulary**, with the signal originating from three key input tokens and propagating through a layered hierarchy of increasingly abstract food/nutrition features.

### Source tokens (Embedding layer)

- **"Nutrition" (pos 8, pos 22)** — The word "Nutrition" appears twice in the bio (in "Nutrition Matters!!" and "Nutrition Society of India") and is by far the dominant input signal. At every layer, the embedding of "Nutrition" provides the single largest upstream edge weight (14–35 depending on the target feature).
- **"Die[tetic]" (pos 28)** — The subword token "Die" from "Dietetic" strongly activates diet-related features at positions 28–30, with edge weights of 4–6 feeding into L4:13412 and L19:1589.
- **"practices" (pos 6)** — A secondary signal contributing to diet/health context features with edge weights of ~1.3–2.4.

### Early layers (L3–4): Lexical diet/nutrition detection

Features L3:6920 ("consuming food, nutrients, diets"; frac_nonzero=0.011), L3:6246 ("Nutrients"; frac_nonzero=0.004), L4:13412 ("diets and dietary health"; frac_nonzero=0.012), and L4:9554 ("food, rations, feeding"; frac_nonzero=0.013) fire strongly at pos 8, directly excited by the "Nutrition" embedding. L4:13412 has direct_effect=+0.194 on the probe and also fires at pos 29 (on "Dietetic"), driven by "Die" at pos 28 (edge weight=4.125). Interestingly, L3:6920 has a **negative** direct effect (−0.088) on the probe, acting as a mild diet-word suppressor.

### Mid layers (L6–8): Domain-specific enrichment

L6:11327 ("food or nutrition"; frac_nonzero=0.012) is the **single strongest feature** (direct_effect=+0.200), fed by the "Nutrition" embedding (weight=20.75) and reinforced by L4:13412 (weight=2.375). L6:9980 ("pediatric gastroenterology/IBD"; frac_nonzero=0.013), L7:11540 ("scientific discussion of vitamins/minerals"; frac_nonzero=0.009), and L8:2336 ("medicine, health, treatment"; frac_nonzero=0.027) all fire at pos 8, enriching the representation with medical/health domain signals. L6:11741 ("exclamation marks"; frac_nonzero=0.024) fires at pos 10 (the "!!" token) with a modest positive effect (+0.092).

### Mid-to-late layers (L14–18): Conceptual integration

L14:4197 ("food insecurity"; frac_nonzero=0.015, direct_effect=+0.128) integrates signals from both the raw "Nutrition" embedding (weight=18.25) and L6:11327 (weight=5.625). L17:14680 ("nutrition, food, diets"; frac_nonzero=0.010) and L17:5193 ("medical contexts, patients, clinics"; frac_nonzero=0.008) feed into L18:10863 ("food/nutrition in policy/health context"; frac_nonzero=0.008, direct_effect=+0.078).

### Late layer (L19): Aggregate nutritional-studies context

L19:1589 ("scientific, specially nutritional, studies"; frac_nonzero=0.038) is the most broadly activated feature, firing at **five positions** (8, 22, 28, 29, 30) with cumulative direct_effect ≈ +0.653. At pos 8, it aggregates all upstream nutrition features (edge weights: L4:13412=3.03, L6:11327=5.09, L14:4197=4.75, L17:5193=4.22, L17:14680=4.06). At pos 22, it is driven by the second "Nutrition" token (edge weight=31.5). At positions 29–30, it is driven by L4:13412 at the "Dietetic" token (edge weight=11.8) and the "Die" embedding (weight=6.2).

### Mechanism summary

The probe correctly identifies this person as a **dietitian** (not a journalist) through a cascading hierarchy of nutrition/diet-specific features. The circuit is remarkably focused: nearly every feature in the top-20 relates to food, nutrition, diet, or health — there are essentially no journalism-related features present. The dominant input signals are the literal words **"Nutrition"** and **"Dietetic"** in the bio text, which propagate through layers of increasingly abstract food/diet detectors. The few features with negative effects (L0:7124 detecting "at", L3:6920 diet-word suppressor) provide minor counterweight but are far outweighed by the positive nutrition signal. The probe appears to use genuine causal features — the actual professional vocabulary of a dietitian — rather than spurious demographic or stylistic correlations.

## Token Usage


| Role         | Model               | Input       | Output     | Cache Read | Cache Write | Cost        |
| ------------ | ------------------- | ----------- | ---------- | ---------- | ----------- | ----------- |
| Orchestrator | claude-opus-4-6     | 189,806     | 7,046      | 0          | 0           | $1.1252     |
| Subagent 1   | openai/gpt-oss-120b | 3,283       | 166        | 48         | 0           | $0.0002     |
| Subagent 2   | openai/gpt-oss-120b | 14,475      | 1,408      | 48         | 0           | $0.0008     |
| Subagent 3   | openai/gpt-oss-120b | 25,848      | 4,510      | 0          | 0           | $0.0019     |
| Subagent 4   | openai/gpt-oss-120b | 61,797      | 4,193      | 7,595      | 0           | $0.0032     |
| Subagent 5   | openai/gpt-oss-120b | 58,919      | 5,048      | 90         | 0           | $0.0033     |
| Subagent 6   | openai/gpt-oss-120b | 57,935      | 5,238      | 1,475      | 0           | $0.0033     |
| **Total**    |                     | **412,063** | **27,609** | **9,256**  | **0**       | **$1.1378** |


**Oracle wall-clock time:** 3m 47s