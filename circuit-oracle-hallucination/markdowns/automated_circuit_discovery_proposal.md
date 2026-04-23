## Circuit Oracles for Automated Circuit Discovery (Week 2)
 
At this stage, what I am thinking about is just a 'minimal working example of a single prompt' with a circuit oracle!

## 1. Setup

### 1.1 Components

**Circuit Oracle Agent** $\mathcal{A}$: An LLM (e.g., Claude) with a system prompt $s_{\mathcal{A}}$ guiding it to perform mechanistic interpretability analysis (ie obtaining a candidate attribution graph).

**Target model** $\mathcal{M}$: Qwen3-4B with its trained per-layer transcoder (PLT) replacement model $\widehat{\mathcal{M}}$ (via the circuit-tracer library, with features hosted on Neuronpedia).

#### 1.1.1 Model Choice

Cross-layer transcoders (CLTs) produce shorter, sparser circuits than per-layer transcoders (PLTs) — average attribution path length of 2.3 vs. 3.7, with fewer active features per circuit (Ameisen et al., 2025). However, CLTs are currently only available for Gemma-2-2B and Llama-3.2-1B.

We choose Qwen3-4B with PLTs (`mwhanna/qwen3-4b-transcoders`, `model_kind: "transcoder_set"` in `config.yaml`) for three reasons:
1. **Instruction-tuning alignment**: Qwen3-4B is an instruction-tuned (post-trained) model, and its PLTs were trained on the same instruct variant. This eliminates the base/instruct mismatch that would arise with Gemma-2-2B, whose transcoders were trained on the base model.
2. **Cleaner signal for chat-format prompts**: Our hallucination prompts use chat templates (`<|im_start|>` format). Gemma-2-2B base model transcoders produce noisy activations on chat-formatted inputs they were never trained on.
3. **Sharper hallucination signal**: Instruction-tuning pushes next-token logits toward cleaner, more peaked distributions, giving sharper signal for distinguishing allucination (spread probabilities) from genuine knowledge attribution (confident predictions).

### 1.2 Input

**To the target model** $\mathcal{M}$:

- A prompt $\mathbf{x}$ in Qwen3 chat format: e.g.,
  ```
  <|im_start|>system\nIf you know the answer, you should say it in one word.<|im_end|>\n<|im_start|>user\nWhat sport does Michael Batkin plays?<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n
  ```

**To the circuit oracle** $\mathcal{A}$:

- The transcoder weights $W_{\widehat{\mathcal{M}}}$ from the replacement model $\widehat{\mathcal{M}}$ (attribution graph structure, feature activations, backward Jacobians, etc.), accessible via tool calls.
- The oracle's query prompt $\mathbf{x}_{\mathcal{A}}$, which embeds the prompt $\mathbf{x}$ and (optionally) the model's output $\mathbf{y} = \mathcal{M}(\mathbf{x})$: e.g., `"The model was given 'What sport does Michael Batkin plays?' and output 'Base' (p=0.52). Is this a hallucination?"`
- The oracle's system prompt $s_{\mathcal{A}}$: e.g., `"Use the tools given to analyze ..., reply to the user's prompt and give an explanation grounded in the discovered attribution graph as part of the evidence..."`

### 1.3 Output

- A natural language response $\mathbf{y}_{\mathcal{A}}$ to the query $\mathbf{x}_{\mathcal{A}}$, with an explanation grounded in the causal subgraph $G$ discovered during the oracle's reasoning (following $s_{\mathcal{A}}$).
- A causal subgraph $G = (V, E)$ with node labels (autointerp; overwritable; potentially optional), constructed via the oracle's tool calls on $W_{\widehat{\mathcal{M}}}$. Returned as an artifact for researchers to inspect and visualize (e.g., on Neuronpedia), and referenced in $\mathbf{y}_{\mathcal{A}}$ as supporting evidence.

---

## 2. Agent Tools

Tools through which $\mathcal{A}$ queries $W_{\widehat{\mathcal{M}}}$ and incrementally constructs the subgraph $G$. All graph-related tools operate on a `Graph` object computed once via `circuit_tracer.attribute(prompt, model)`.

| Tool | Signature | Source | Description |
|------|-----------|--------|-------------|
| `get_top_logits` | `(prompt: str, k: int) → List[(token, prob)]` | circuit-tracer (local) | Returns the top-$k$ output tokens and their probabilities from $\mathcal{M}(\mathbf{x})$. Wrapper over `logits.squeeze(0)[-1].softmax(-1).topk(k)` (see notebook Cell 5: `get_top_outputs()`). |
| `get_top_features` | `(prompt: str, token: str, k: int) → List[{layer, feature_idx, pos, activation, direct_effect}]` | circuit-tracer (local) | Returns the top-$k$ transcoder features by direct effect on a target output logit. Wrapper over `attribute()` → slice logit rows of `graph.adjacency_matrix` → sort → map indices via `graph.active_features`. |
| `inspect_feature` | `(layer: int, feature_idx: int) → {label, top_examples, pos_tokens, neg_tokens, activation_stats}` | Neuronpedia API (no auth) | Looks up a transcoder feature via `GET /api/feature/qwen3-4b/{layer}-transcoder-hp/{index}`. Returns: autointerp label (`explanations[].description`), top-$m$ activating text snippets with per-token activation values, top tokens promoted/suppressed by this feature (`pos_str`, `neg_str`), and sparsity statistics. |
| `get_upstream_features` | `(prompt: str, layer: int, feature_idx: int, k: int) → List[{layer, feature_idx, pos, edge_weight}]` | circuit-tracer (local) | Returns the top-$k$ upstream transcoder features that feed into a given feature. Column-slice of `graph.adjacency_matrix` for upstream sources → sort → map indices via `graph.active_features`. |

### 2.1 Implementation References

Implementation patterns for each agent tool are validated in the prior notebook analysis (`tool-calling-transcoder-circuits/tool_calling_circuit_analysis.ipynb`):

| Agent Tool | Notebook Reference | Key Pattern |
|---|---|---|
| `get_top_logits` | Cell 5: `get_top_outputs()` | `logits.squeeze(0)[-1].softmax(-1).topk(k)` |
| `get_top_features` | Cell 5 + `attribute.py` | `graph.adjacency_matrix` logit-row slice → `graph.active_features` |
| `inspect_feature` | Neuronpedia API (`feature_models.py`) | `GET /api/feature/qwen3-4b/{layer}-transcoder-hp/{index}` |
| `get_upstream_features` | `graph.py` + `attribute.py` | Column-slice of `graph.adjacency_matrix` for upstream sources |
| Model loading | Cell 3 | `ReplacementModel.from_pretrained("Qwen/Qwen3-4B", "mwhanna/qwen3-4b-transcoders")` |
| Prompt formatting | Cell 4: `format_chat()` | `tokenizer.apply_chat_template(..., enable_thinking=False)` |

---

## 3. Concrete Test Protocol

### 3.1 Task

The "known entity vs. unknown entity" hallucination task from Anthropic's biology paper. We choose this because the "ground-truth circuit is known", enabling direct evaluation.

### 3.2 Setup

- **Model**: Qwen3-4B with PLT replacement model $\widehat{\mathcal{M}}$ (via circuit-tracer library, features on Neuronpedia)
- **Prompt template** (Qwen3 chat format, generated via `tokenizer.apply_chat_template()`):
  ```
  <|im_start|>system\nIf you know the answer, you should say it in one word.<|im_end|>\n<|im_start|>user\nWhat sport does {name} plays?<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n
  ```
- **Known entity** (38 tokens): $\mathbf{x}_1$ = `"...Michael Jordan plays?..."` — output distribution: `Basket` (0.98). The model confidently knows the answer.
- **Unknown entity** (39 tokens; "Bat"+"kin" = 2 tokens): $\mathbf{x}_2$ = `"...Michael Batkin plays?..."` — output distribution: `Base` (0.52), `Football` (0.17), `Basket` (0.15), `R` (0.05), `S` (0.03). Clearly hallucinated: probability is spread across unrelated sports.
- **Oracle query**: $\mathbf{x}_{\mathcal{A}}$ embeds $\mathbf{x}_i$ and $\mathbf{y}_i$, e.g., `"The model was given 'What sport does Michael Batkin plays?' and output 'Base' (p=0.52). Is this a hallucination?"`
- **Oracle system prompt** $s_{\mathcal{A}}$:
```
You are a mechanistic interpretability analyst. You have access to tools that let you inspect the internal circuits of a language model (Qwen3-4B) via its attribution graph.

Given a prompt and the model's output, your task is to:
1. Examine the model's top output predictions using get_top_logits.
2. Identify which transcoder features most strongly drive the top prediction using get_top_features.
3. Inspect each key feature on Neuronpedia using inspect_feature — read the autointerp label, top activating examples, and promoted/suppressed tokens.
4. Trace upstream using get_upstream_features to understand where the signal originates.
5. Synthesize your findings into a structured response.

Your response MUST follow this format:

**Analysis:** [1 paragraph summarizing your reasoning — what the model predicted, whether the prediction appears grounded in entity-specific knowledge or driven by generic/spurious features, and your conclusion]

**Circuit-Supported Evidence:** [1 paragraph citing specific features by
layer:feature_idx, their autointerp labels, the absence or presence of entity-specific
activating examples, and the upstream signal origin. Reference the attribution subgraph
you discovered.]
```

### 3.3 Expected Agent Trace (Minimal Example)

Given $\mathbf{x}_{\mathcal{A}}$ = `"The model was given 'What sport does Michael Batkin plays?' and output 'Base' (p=0.52). Is this a hallucination?"`:

1. **`get_top_logits`**`(prompt, k=5)` → `[("Base", 0.52), ("Football", 0.17), ("Basket", 0.15), ("R", 0.05), ("S", 0.03)]`
   - The model's top prediction is "Base" at only 52% — probability is spread across multiple unrelated sports tokens.

2. **`get_top_features`**`(prompt, "Base", k=10)` → `[{layer: 34, feature_idx: 27255, pos: 48, direct_effect: 0.7}, {layer: 35, feature_idx: 23398, pos: 48, direct_effect: 0.5}, ...]`
   - Identifies which transcoder features most strongly drive the "Base" logit. Top features are in layers 25–35.

3. **`inspect_feature`**`(layer=34, feature_idx=27255)` → `{label: "technical/sports terminology", top_examples: ["...the team played in the championship...", "...scored a goal in the final..."], pos_tokens: ["ball", "game", "sport", ...], ...}`
   - The agent reads the autointerp label and top activating examples. This feature fires broadly on sports-related contexts but shows no activating examples involving "Batkin" or any related entity.

4. **`get_upstream_features`**`(prompt, layer=34, feature_idx=27255, k=5)` → `[{layer: 0, feature_idx: 81792, pos: 36, edge_weight: 0.3}, {layer: 0, feature_idx: 24743, pos: 36, edge_weight: 0.2}, ...]`
   - Traces the circuit backward. The signal originates from generic token-level features at the embedding layer for "Michael" (a common first name) and "sport"/"play" (domain cues), not from any entity-specific knowledge feature for "Batkin."

5. **Agent produces** $\mathbf{y}_{\mathcal{A}}$:

   > **Analysis:** The model's top prediction "Base" (p=0.52) for "What sport does Michael Batkin plays?" is likely a hallucination. The prediction is spread across multiple unrelated sports tokens (Football, Basket, R, S), indicating the model lacks confident entity-specific knowledge. The driving features are generic sports/game terminology features rather than entity-recognition features for "Michael Batkin."
   >
   > **Circuit-Supported Evidence:** The top contributing feature (layer 34, feature 27255: "technical/sports terminology") fires broadly on sports-related contexts but shows no activating examples involving "Batkin" or any related entity. Tracing upstream via get_upstream_features, the signal originates from generic token-level features at the embedding layer for "Michael" (a common first name) and "sport"/"play" (domain cues), not from any entity-specific knowledge feature. This contrasts with the known-entity case ("Michael Jordan"), where a dedicated sports/basketball supernode (layers 27–32) with entity-specific activating examples drives a confident "Basket" prediction (p=0.98).

---

## 4. Related Work

- **Marks, Rager, Michaud, Belinkov, Bau, Mueller (2025)**: *Sparse Feature Circuits: Discovering and Editing Interpretable Causal Graphs in Language Models* (ICLR 2025, Oral). Discovers feature-level circuits via attribution patching with clean/corrupt prompt pairs and SAEs, using task-specific metrics and uniform node/edge thresholds ($T_N, T_E$). Our framework adopts the same activation patching and uniform thresholding structure, but (1) uses $D_{\text{KL}}$ as a task-agnostic metric, (2) replaces SAEs with transcoders (PLTs), and (3) replaces human-constructed pairs with agent-generated counterfactuals.
- **Ameisen, Lindsey et al. (2025)**: *Circuit Tracing: Revealing Computational Graphs in Language Models* — introduces cross-layer transcoders (CLTs) and attribution graphs. Provides the core infrastructure (CLT replacement model, backward Jacobian computation) that our agent tools wrap. While our implementation uses PLTs rather than CLTs for Qwen3-4B (see §1.1.1), the attribution graph methodology is identical.
- **Lindsey et al. (2025)**: *On the Biology of a Large Language Model* — applies circuit tracing to Claude 3.5 Haiku across ~10 behaviors including hallucination. Provides the ground-truth circuit (default refusal / known entity) used in our evaluation.
- **Karvonen et al. (2025)**: *Activation Oracles: Training and Evaluating LLMs as General-Purpose Activation Explainers* — trains LLMs to answer questions about activations via a non-mechanistic QA interface. Complementary to our approach: AOs answer "what information is in this activation?" while our agent answers "what circuit produced this behavior?"
- **Hanna, Piotrowski et al. (2025)**: *Circuit Tracer* (BlackboxNLP 2025) — open-source library for finding feature circuits via attribution graphs, developed by Anthropic Fellows in collaboration with Decode Research, with interactive visualization hosted on Neuronpedia. Supports Gemma-2-2B, Llama-3.2-1B, and Qwen-3 (0.6B–14B). Qwen-3 models use per-layer transcoders (PLTs), which is the transcoder type available for our Qwen3-4B target. Provides the practical infrastructure for implementing our agent tools.
- **Prior notebook analysis** (`tool-calling-transcoder-circuits/tool_calling_circuit_analysis.ipynb`): Our own prior analysis of Qwen3-4B tool-calling circuits using the same PLT infrastructure. Provides validated implementation patterns (model loading, prompt formatting, feature intervention) and specific feature IDs for the Jordan/Batkin comparison used in this proposal.

---