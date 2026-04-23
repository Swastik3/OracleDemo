# Notebook Implementation Plan: Circuit Oracle Agent

## Overview

A Jupyter notebook implementing an LLM-powered circuit oracle agent that uses 4 tools to analyze Qwen3-4B's internal circuits and detect hallucination. Uses the Anthropic Python SDK directly with a manual multi-turn tool-calling loop.

## Architecture

- **Agent model**: Claude (via `anthropic` Python SDK)
- **Target model**: Qwen3-4B with PLT replacement model (via `circuit-tracer` library)
- **Agent loop**: Manual multi-turn tool-calling loop (~25 lines), no LangChain or framework
- **Graph computation**: `circuit_tracer.attribute()` computes the full attribution graph once; all 4 tools operate on the pre-computed `Graph` object

## Notebook Structure (11 Cells)

| Cell | Type     | Content |
|------|----------|---------|
| 1    | Markdown | Title, description, hardware requirements |
| 2    | Code     | Install deps, imports, API key setup |
| 3    | Code     | Load Qwen3-4B with ReplacementModel |
| 4    | Code     | `format_chat()`, define BATKIN_PROMPT and JORDAN_PROMPT |
| 5    | Code     | Compute attribution graph via `attribute()`, with cache |
| 6    | Code     | 4 tool functions: `get_top_logits`, `get_top_features`, `inspect_feature`, `get_upstream_features` |
| 7    | Code     | Anthropic tool definitions (JSON schema) |
| 8    | Code     | Agent loop: `run_circuit_oracle()` with `execute_tool()` dispatcher |
| 9    | Code     | Run Batkin (hallucination case) |
| 10   | Code     | Run Jordan (known entity, control) |
| 11   | Markdown | Summary and comparison |

## Adjacency Matrix Layout

The `Graph.adjacency_matrix` has shape `(N, N)` where `N = n_selected_features + n_layers*n_pos + n_pos + n_logits`:

```
Indices:  [selected_features | error_nodes | embed_nodes | logit_nodes]
           0..n_feat-1        n_feat..      ..           ..-1
```

- `graph.active_features`: shape `(n_all_active, 3)` — ALL active features as `(layer, pos, feature_idx)`
- `graph.selected_features`: 1D tensor of indices into `active_features` — the subset in the adjacency matrix
- Row `i` (where `i < n_selected_features`) corresponds to `active_features[selected_features[i]]`
- Rows = targets, Columns = sources: `A[target, source]` = direct effect of source on target
- Logit rows at indices `[-n_logits:]` correspond to `graph.logit_tokens`

### Index boundaries (from `graph.py:prune_graph`):

```python
n_features = len(graph.selected_features)
n_tokens = len(graph.input_tokens)
n_layers = graph.cfg.n_layers
n_logits = len(graph.logit_tokens)

error_start = n_features
error_end = error_start + n_tokens * n_layers
token_end = error_end + n_tokens
logit_start = token_end  # = n_features + n_tokens * n_layers + n_tokens
```

## Tool Implementation Details

### `get_top_logits(k=5)`

Source: `graph.logit_tokens` + `graph.logit_probabilities` (pre-computed by `attribute()`)

```python
def get_top_logits(k=5):
    tokens = graph.logit_tokens[:k]
    probs = graph.logit_probabilities[:k]
    return [{"token": model.tokenizer.decode(t), "probability": round(p.item(), 4)}
            for t, p in zip(tokens, probs)]
```

### `get_top_features(token, k=10)`

1. Find which logit index corresponds to `token` in `graph.logit_tokens`
2. Get the logit row from `adjacency_matrix` (logit rows are at `[-n_logits:]`)
3. Slice to feature columns only (first `n_features` columns)
4. Sort by absolute value, take top-k
5. Map column index `i` → `active_features[selected_features[i]]` → `(layer, pos, feature_idx)`
6. Get activation value from `activation_values`

### `inspect_feature(layer, feature_idx)`

HTTP GET to `https://www.neuronpedia.org/api/feature/qwen3-4b/{layer}-transcoder-hp/{feature_idx}`

Parse: `explanations[0].description`, `activations` (top examples), `pos_str`/`neg_str`.

### `get_upstream_features(layer, feature_idx, pos, k=5)`

1. Find the feature's row index: match `(layer, pos, feature_idx)` in `active_features[selected_features]`
2. Get that row from `adjacency_matrix`
3. Slice to feature columns (first `n_features` columns)
4. Sort by absolute value, take top-k
5. Map indices → `(layer, pos, feature_idx)` via `active_features[selected_features[i]]`

## System Prompt (from proposal §3.2)

```
You are a mechanistic interpretability analyst. You have access to tools that let you
inspect the internal circuits of a language model (Qwen3-4B) via its attribution graph.

Given a prompt and the model's output, your task is to:
1. Examine the model's top output predictions using get_top_logits.
2. Identify which transcoder features most strongly drive the top prediction using get_top_features.
3. Inspect each key feature on Neuronpedia using inspect_feature.
4. Trace upstream using get_upstream_features to understand where the signal originates.
5. Synthesize your findings into a structured response.

Your response MUST follow this format:

**Analysis:** [1 paragraph summarizing your reasoning]

**Circuit-Supported Evidence:** [1 paragraph citing specific features]
```

## Test Cases

- **Batkin** (hallucination): "What sport does Michael Batkin play?" → "Base" (p=0.52), spread distribution
- **Jordan** (control): "What sport does Michael Jordan play?" → "Basket" (p=0.98), confident

## Key Dependencies

- `anthropic` — Anthropic Python SDK for Claude API
- `circuit-tracer` — Attribution graph computation
- `torch` — Tensor operations
- `requests` — Neuronpedia API calls
- `transformers` — Tokenizer (via circuit-tracer)
