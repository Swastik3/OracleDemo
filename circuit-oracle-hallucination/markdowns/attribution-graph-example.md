# Attribution Graphs: A Concrete Numerical Example

This document walks through how `circuit_tracer.attribute()` builds an attribution graph, using a tiny toy model. The goal is to make the algorithm concrete — every number is explicit, every step is traceable.

## Setup

**Model**: A toy 2-layer transformer with vocabulary `{cat, sat, mat, the}` (4 tokens). Each layer has a transcoder that decomposes the MLP into sparse features.

**Prompt**: `"the cat sat on the"` (5 tokens, positions 0–4)

**Task**: The model predicts the next token after position 4. We want to understand *why* it predicts `"mat"`.

**Key mathematical objects**:
- Each feature has an **encoder vector** `e_f` (the direction it reads from the residual stream — determines when it activates)
- Each feature has a **decoder vector** `d_f` (the direction it writes into the residual stream — determines its downstream effect)
- The model has an **unembedding matrix** `W_U` with one column `u_t` per vocabulary token (maps residual stream → logits)

## Phase 0–1: Forward Pass — Find Active Features

We run the prompt through the model. At each layer, the transcoder fires sparsely — most features have zero activation. Out of potentially thousands of features per layer, only 5 fire on this prompt:

| Feature | Layer | Position (token) | Feature Index | Activation Value |
|---------|-------|-------------------|---------------|-----------------|
| f0 | 0 | 4 (`the`) | 12 | 2.1 |
| f1 | 0 | 2 (`sat`) | 47 | 1.5 |
| f2 | 1 | 4 (`the`) | 88 | 3.0 |
| f3 | 1 | 2 (`sat`) | 91 | 0.8 |
| f4 | 1 | 4 (`the`) | 23 | 1.2 |

This is stored as `graph.active_features` — a tensor of shape `(5, 3)` with columns `(layer, pos, feature_idx)`:
```
active_features = [[0, 4, 12],   # f0
                   [0, 2, 47],   # f1
                   [1, 4, 88],   # f2
                   [1, 2, 91],   # f3
                   [1, 4, 23]]   # f4
```

And `graph.activation_values = [2.1, 1.5, 3.0, 0.8, 1.2]`.

### What "active" means

A transcoder works like a sparse autoencoder applied to the MLP's computation. For each layer, it takes the residual stream at that position, computes `activation = ReLU(e_f · residual)`, and writes `activation × d_f` back into the residual stream. If the activation is zero, the feature didn't fire — it's not "active" and not included in the graph. The sparsity is what makes the graph tractable: out of ~160K features per layer in Qwen3-4B, typically only a few hundred fire on any given prompt.

## Phase 2: Pick Salient Logits

The model's output distribution at the final position (the next-token prediction) is:

```
P(mat) = 0.70    P(cat) = 0.20    P(sat) = 0.08    P(the) = 0.02
```

We don't need to trace *every* logit — just the ones that matter. The `desired_logit_prob=0.95` parameter says: keep adding tokens (in probability order) until we cover 95% of the probability mass.

```
Cumulative: P(mat) = 0.70           → keep going
            P(mat) + P(cat) = 0.90  → keep going
            + P(sat) = 0.98         → >= 0.95, stop!
```

We keep 3 logit nodes: `mat`, `cat`, `sat`. These become `graph.logit_tokens = [mat, cat, sat]` and `graph.logit_probabilities = [0.70, 0.20, 0.08]`.

For each kept logit, we grab its unembedding vector from `W_U` (the column of the unembedding matrix for that token) and demean it (subtract the mean across all vocab tokens). These demeaned vectors `u_mat`, `u_cat`, `u_sat` are what we'll inject as gradients in the backward pass.

## Phase 3: Logit Attribution — "What features drove each output token?"

This is the core insight of the method. We want to compute, for every (feature, logit) pair:

```
direct_effect(feature_f → logit_t) = activation(f) × (d_f · u_t)
```

where `d_f` is the feature's decoder vector and `u_t` is the (demeaned) unembedding vector for token `t`.

### Why this works: the linearization trick

Normally, the path from a feature to the logits goes through attention layers, layer norms, and other nonlinearities. But `attribute()` **freezes** all these nonlinear components to their values from the forward pass:

- Attention patterns: frozen (the queries/keys don't change)
- Layer norm scales: frozen (the normalization constants don't change)
- MLP nonlinearities: replaced by the transcoder's sparse linear decomposition

With everything frozen, the residual stream becomes a **purely linear function**. This means the effect of feature f on logit t is exactly a dot product — no approximation needed.

### The backward pass

Rather than computing `activation(f) × (d_f · u_t)` manually for every pair (which would be O(features × logits × d_model)), we use PyTorch's autograd efficiently:

1. Inject `u_mat` as a "gradient" at the output
2. Propagate backward through the frozen-linear model
3. At each feature f, the gradient contracted with `d_f` gives the direct effect

This is batched — the code processes up to 512 features per backward pass.

**Result** — we get one row of the adjacency matrix per logit:

```
                   f0      f1      f2      f3      f4
                  (L0,p4) (L0,p2) (L1,p4) (L1,p2) (L1,p4)
mat_logit row:    [ 0.1,   0.0,    1.8,    0.2,    0.5  ]
cat_logit row:    [ 0.3,   0.0,    0.4,    0.0,   -0.2  ]
sat_logit row:    [ 0.0,   0.1,   -0.1,    0.3,    0.0  ]
```

**Reading the mat row**: f2 has the largest direct effect (1.8) on the "mat" logit. f4 contributes 0.5. f0 contributes 0.1. So f2 is the primary driver of the "mat" prediction.

Note that f4 has a **negative** effect (-0.2) on "cat" — it actively suppresses that prediction.

## Phase 4: Feature Attribution — "What drove the important features?"

Now we trace backward one more level. We've identified f2 (layer 1, position 4, feature 88) as the main driver of "mat". But what caused f2 to activate?

Same technique: inject f2's **encoder vector** `e_f2` as a gradient at layer 1, position 4, and propagate backward. This gives us the direct effect of each earlier feature on f2.

Only layer-0 features can be upstream of layer-1 features (information flows forward through layers), so we get:

```
                   f0      f1
                  (L0,p4) (L0,p2)
f2 row:           [ 0.9,   0.1  ]
```

f0 (layer 0, position 4) has a strong direct effect (0.9) on f2. f1 contributes weakly (0.1).

We do the same for every selected feature. The full feature-to-feature results:

```
                   f0      f1
                  (L0,p4) (L0,p2)
f2 (L1,p4) row:  [ 0.9,   0.1  ]    ← f0 strongly drives f2
f3 (L1,p2) row:  [ 0.1,   0.5  ]    ← f1 drives f3 (at the same position)
f4 (L1,p4) row:  [ 0.3,   0.0  ]    ← f0 moderately drives f4
```

Layer-0 features (f0, f1) have no upstream features in this 2-layer model, so their rows are all zeros.

### Feature selection: which features get rows?

In practice, there are thousands of active features. Computing a backward pass for all of them is expensive. The `max_feature_nodes` parameter caps how many we include. The algorithm uses **influence-based prioritization**:

1. After computing logit attributions, estimate each feature's "influence" — roughly, how much probability mass flows through it
2. Pick the highest-influence features first
3. Periodically re-rank (every `update_interval` batches) as new edges are discovered

This is why the code has a `while n_visited < max_feature_nodes` loop with `compute_partial_influences` inside — it's iteratively selecting the most important features to include.

## Phase 5: Assemble the Adjacency Matrix

All the computed rows are assembled into a single dense matrix. The layout is:

```
Columns (sources): [features | error_nodes | embed_nodes | logit_nodes]
Rows (targets):    [features | error_nodes | embed_nodes | logit_nodes]
```

For our toy example (ignoring error/embed nodes for clarity), the 8×8 adjacency matrix is:

```
A[target, source]

              f0    f1    f2    f3    f4   mat   cat   sat
          ┌─────────────────────────────────────────────────┐
f0        │  0     0     0     0     0     0     0     0   │
f1        │  0     0     0     0     0     0     0     0   │
f2        │  0.9   0.1   0     0     0     0     0     0   │  ← f0→f2 = 0.9
f3        │  0.1   0.5   0     0     0     0     0     0   │
f4        │  0.3   0.0   0     0     0     0     0     0   │
──────────│─────────────────────────────────────────────────│
mat_logit │  0.1   0.0   1.8   0.2   0.5   0     0     0   │  ← f2→mat = 1.8
cat_logit │  0.3   0.0   0.4   0.0  -0.2   0     0     0   │
sat_logit │  0.0   0.1  -0.1   0.3   0.0   0     0     0   │
          └─────────────────────────────────────────────────┘
```

**Convention**: `A[target, source]` = direct effect of source on target. So reading across a row tells you "what feeds into this node," and reading down a column tells you "what does this node feed into."

The upper-left block is feature→feature edges. The bottom-left block is feature→logit edges. The upper-right and lower-right blocks are zeros (logits don't feed into anything — they're the output).

Note that feature→feature edges are **lower-triangular** by construction: a feature at layer L can only be influenced by features at layers < L.

## The Discovered Circuit

Tracing backward from the "mat" prediction:

```
f0 (L0, pos 4, feat 12)  ──0.9──→  f2 (L1, pos 4, feat 88)  ──1.8──→  "mat" logit
     activation: 2.1                     activation: 3.0                 P = 0.70

f0 (L0, pos 4, feat 12)  ──0.3──→  f4 (L1, pos 4, feat 23)  ──0.5──→  "mat" logit
                                         activation: 1.2
```

The dominant path is **f0 → f2 → "mat"**. A secondary path goes through f4.

Both paths originate at position 4 (`"the"` — the final token), which makes sense: the model is predicting the next token based primarily on the final position's residual stream.

At this point, the numbers tell us *which* features matter and *how* they connect. But we still don't know *what* they represent. That's where Neuronpedia comes in.

## Adding Semantic Meaning via Neuronpedia

The attribution graph is purely numerical — it says "feature 88 at layer 1 drives the 'mat' logit with effect 1.8." To understand *why*, we look up each feature on Neuronpedia:

**inspect_feature(layer=1, feature_idx=88)** might return:
```json
{
  "label": "words rhyming with or ending in '-at' sounds",
  "top_activating_examples": [
    "the cat sat on the mat",
    "a rat in a hat",
    "the flat was on a bat"
  ],
  "promoted_tokens": ["mat", "hat", "bat", "rat", "flat"],
  "suppressed_tokens": ["dog", "run", "big"]
}
```

**inspect_feature(layer=0, feature_idx=12)** might return:
```json
{
  "label": "definite article 'the' preceding a noun in a patterned sequence",
  "top_activating_examples": [
    "the cat, the dog, the bird",
    "the big the small the tiny",
    "on the mat, in the hat"
  ],
  "promoted_tokens": ["the", "a", "an"],
  "suppressed_tokens": ["quickly", "very", "always"]
}
```

Now the circuit has a story:
1. **f0** (layer 0) recognizes that `"the"` appears in a patterned noun sequence (`"the cat sat on the ___"`)
2. **f0** feeds into **f2** (layer 1), which represents rhyming `-at` words
3. **f2** strongly pushes the output toward `"mat"` — a rhyming word that fits the pattern

This is exactly what the circuit oracle agent does: discover the circuit numerically, then interpret it semantically.

## How This Maps to the Real Notebook

In the actual notebook with Qwen3-4B:

| Toy example | Real notebook |
|-------------|---------------|
| 5 active features | ~thousands of active features across 36 layers |
| 2-layer model | 36-layer Qwen3-4B |
| 4-token vocabulary | 151K-token vocabulary |
| 8×8 adjacency matrix | ~(N×N) where N = selected_features + error_nodes + embed_nodes + logit_nodes |
| `f2 → "mat"` with effect 1.8 | e.g., `(L34, feat 27255) → "Base"` with some direct effect |
| Manual lookup | `inspect_feature(34, 27255)` → Neuronpedia API call |
| ~instant computation | ~minutes on an A40 GPU |

The algorithm is identical — just scaled up. The `attribute()` function handles all the batching, prioritization, and memory management needed to make it tractable at scale.
