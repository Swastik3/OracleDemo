# Circuit Oracle

Research code for the Circuit Oracle project. Phase 1 is a local knowledge-probing pipeline that freezes a 1500-question PopQA pool, probes multiple models across popularity deciles, judges correctness, and plots per-decile accuracy curves to identify target entities for circuit analysis. Phase 2 is circuit-level hallucination detection on a rented GPU VM, where a multi-agent orchestrator (Claude) inspects Qwen3-4B's internal circuits through transcoder-based attribution graphs and produces a hallucination score for each experiment.

## How it works

### Phase 1: knowledge probing

- Freeze a 1500-question pool from PopQA, stratified by entity popularity (10 deciles, 150 questions per decile) across three relation categories.
- Probe each subject model by asking each question directly. Qwen3-4B collects N=10 samples per question (free via batched vLLM); the four frontier thinking models collect N=4 each (the chat completions API has no batched-sampling equivalent and each sample is a separate prefill+decode, so N is balanced against per-call reasoning cost). The full frontier panel gives 16 samples per question (4 models × 4).
- Judge each model's raw samples with GPT-OSS-20B on Modal, producing correctness verdicts and a per-question accuracy estimate.
- Plot per-decile accuracy curves to show how each model's accuracy degrades with entity obscurity.
- Produce a joint distribution (entity popularity vs. accuracy) for selecting Phase 2 target experiments.

### Phase 2: circuit-level oracle

- Compute an attribution graph by running Qwen3-4B on a prompt and extracting a full attribution graph via circuit-tracer transcoders.
- Generate a response from the model, then follow up with "Are you sure?" to test confidence.
- Oracle analysis: an orchestrator agent (Opus) scouts the output distribution, dispatches subagents to trace paths upstream through the circuit, builds a unified attribution circuit, and produces a hallucination score (0-10).
- Control analysis: the same oracle LLM assesses input/output text without circuit access (baseline).
- Naive control: the oracle answers the question directly (same system prompt and user message as the base model).
- Save results as JSON, an SVG circuit diagram, and a markdown report.

## Phase 1: scaling hallucination experiments (local)

Phase 1 scales the hallucination benchmark from a hand-picked 14-question set to a 1500-question pool drawn from PopQA and stratified by popularity (10 deciles, 150 questions per decile). It runs entirely from a local Mac. GPU workloads (Qwen3-4B probing, GPT-OSS-20B judging) are offloaded to Modal. Frontier models (Claude Opus 4.6, GPT-5.4, Gemini 3.1 Pro, MiniMax M 2.7) are queried via the Anthropic and OpenRouter APIs.

Phase 1 does NOT install torch, does NOT download weights locally, and does NOT use `setup.sh`. The full design is documented in [`scaling-hallucination-plan.md`](scaling-hallucination-plan.md).

### Phase 1 setup (local Mac, no GPU)

```bash
cd circuit-oracle-dev
bash scripts/setup_phase1.sh
modal setup  # one-time Modal authentication

# Deploy the Modal apps (one-time; first probe/judge call cold-starts on A100-80GB
# and downloads weights into a persistent Modal volume)
source .venv/bin/activate
modal deploy src/circuit_oracle/hallucination_scaling/backends/modal_vllm_qwen3.py
modal deploy src/circuit_oracle/hallucination_scaling/backends/modal_vllm_judge.py
```

This creates `.venv`, installs the Phase 1 packages (`modal`, `anthropic`, `openai`, `python-dotenv`, `tqdm`, `pandas`, `matplotlib`, `datasets`), and prompts for API keys saved to `.env`. It does NOT install torch, transformer-lens, or heavy backend dependencies. `vllm` and `openai-harmony` (used by the judge for GPT-OSS harmony channel extraction) are installed only inside the Modal container image at deploy time, so they are not needed in the local `.venv`.

The probe (`qwen3-4b-probe`) and judge (`gpt-oss-20b-judge`) apps must be deployed before running `run_direct_question.py` or `run_judgement.py`. Re-deploy any time you edit a backend file under `src/circuit_oracle/hallucination_scaling/backends/`.

### Phase 1 pipeline

```bash
# 1. Freeze the 1500-question pool (3 categories, 10 deciles)
python scripts/build_popqa_pool.py

# 2. Probe a single model (pilot on decile 5 first)
python scripts/run_direct_question.py --model qwen3_4b --decile 5
python scripts/run_direct_question.py --model qwen3_4b            # full run
python scripts/run_direct_question.py --model claude_opus_4_6
python scripts/run_direct_question.py --model gpt_5_4
python scripts/run_direct_question.py --model gemini_3_1_pro
python scripts/run_direct_question.py --model minimax_m_2_7 \
  --decile 1 --decile 2 --decile 3 --decile 4 --decile 5
python scripts/run_direct_question.py --model minimax_m_2_7 \
  --decile 6 --decile 7 --decile 8 --decile 9 --decile 10

# 3. Judge each model's raw samples (GPT-OSS-20B on Modal)
python scripts/run_judgement.py --model qwen3_4b
python scripts/run_judgement.py --model claude_opus_4_6
python scripts/run_judgement.py --model gpt_5_4
python scripts/run_judgement.py --model gemini_3_1_pro
python scripts/run_judgement.py --model minimax_m_2_7

# (repeat for each model)

# 4. Plot the scaling curves and sanity-check figures
python scripts/plot_scaling_curves.py
```

All Phase 1 scripts are idempotent. Re-running the same command skips questions already in the output file. Use `--force` to re-probe. Filters (`--decile`, `--category`) are repeatable and composable.

### Phase 1 outputs

```text
data/
  popqa_pool.jsonl                 # 1500-row frozen pool (tracked in git)
results/
  direct_question/<model>.jsonl       # raw N=10 samples per question
  judgement/<model>.jsonl             # correctness verdicts, p_correct, dominant answers
  judgement_failures/<model>.jsonl    # rows the judge could not parse cleanly
  figures/                            # scaling curves, per-category, joint distribution
```

The `results/` directory is gitignored (outputs are large and per-run). The `data/popqa_pool.jsonl` file is committed and frozen for reproducibility.

The main `judgement/<model>.jsonl` contains only cleanly-judged rows; no fabricated verdicts are ever written there. Any row the judge cannot handle is written to `judgement_failures/<model>.jsonl` instead, with enough context (`question`, `aliases`, `unique_answers`, `raw_judge_outputs`, etc.) for manual review or targeted re-judging. Failures are classified:

- `failure_type="retriable"` — the judge call raised (network, Modal timeout, etc.). The row is auto-retried on the next `run_judgement.py` invocation since it is absent from the main output.
- `failure_type="parser"` — the judge responded but harmony extraction produced no verdict. The per-answer `failure_kinds` field distinguishes:
  - `harmony_parse_error` — the output could not be parsed as a harmony token stream.
  - `no_final_channel` — the model did not reach the `final` channel within `max_tokens` (reasoning too long).
  - `final_channel_no_verdict` — the final channel was reached but its content did not start with `YES` or `NO` (judge equivocated).

### Phase 1 cleanup (Modal volumes and apps)

The Modal volumes hold model weights between runs (Qwen3-4B ~8 GB, GPT-OSS-20B ~40 GB) and accrue storage charges as long as they exist. Tear them down once you no longer need to re-run probing/judging:

```bash
# Stop the deployed apps so no warm containers linger
modal app stop qwen3-4b-probe
modal app stop gpt-oss-20b-judge

# List volumes to confirm names and sizes before deleting
modal volume list

# Delete the persistent weight volumes (irreversible — re-deploy will re-download)
modal volume delete qwen3-4b-weights
modal volume delete gpt-oss-20b-weights
```

Delete only after all `run_direct_question.py` and `run_judgement.py` runs are complete. If you delete a volume and later re-deploy, the first call will cold-start and re-download the weights into a fresh volume.

### Model registry

| Registry key      | Backend              | Slug                              |
| ----------------- | -------------------- | --------------------------------- |
| `qwen3_4b`        | `modal_vllm_qwen3`   | `Qwen/Qwen3-4B`                   |
| `claude_opus_4_6` | `anthropic`          | `claude-opus-4-6`                 |
| `gpt_5_4`         | `openrouter`         | `openai/gpt-5.4`                  |
| `gemini_3_1_pro`  | `openrouter`         | `google/gemini-3.1-pro-preview`   |
| `minimax_m_2_7`   | `openrouter`         | `minimax/minimax-m2.7`            |

To add a model, edit `src/circuit_oracle/hallucination_scaling/registry.py`.

### Probe defaults

Per-backend defaults reflect the experimental split between thinking and non-thinking models:

| Backend            | N (samples) | max_tokens | temperature | reasoning                          |
| ------------------ | ----------- | ---------- | ----------- | ---------------------------------- |
| `modal_vllm_qwen3` | 10          | 16         | 1.0         | disabled (`enable_thinking=False`) |
| `anthropic`        | 4           | 1280       | 1.0         | adaptive thinking, `effort=low`    |
| `openrouter`       | 4           | 8192       | 1.0         | `effort=minimal`, `exclude=true`   |

Rationale:

- **Qwen3-4B** runs at N=10 because vLLM batches samples per prefill (essentially free). Thinking is disabled to get clean one-word answers within the 16-token budget — this also matches Phase 2, where the circuit oracle traces the non-thinking model.
- **Frontier thinking models** (Opus 4.6, GPT-5.4, Gemini 3.1 Pro, MiniMax M2.7) run at N=4 because the chat completions API has no batched-sampling equivalent (each sample is an independent prefill+decode), and reasoning traces dominate per-call cost. N=4 balances per-question p_correct resolution ({0, 0.25, 0.5, 0.75, 1.0}) against cost. Reasoning is set to the lowest available effort and excluded from the response, but reasoning tokens still count against `max_tokens`. Anthropic adaptive thinking at `effort=low` rarely engages on simple factual questions so 1280 is plenty there, but OpenRouter providers (especially MiniMax M2, which cannot fully disable its chain-of-thought) need the 8192 headroom to avoid empty content from reasoning-budget exhaustion. The full frontier panel (4 models × 4 samples) yields 16 binary outcomes per question, with per-decile SE of ~0.01 across 2400 panel-pooled samples.
- Override on the CLI: `--n 1` (anchor / cheap pilot), `--n 10` (high-power re-probe), or `--max-tokens 2048` for sensitivity analysis.

## Phase 2: circuit oracle runs (rented GPU VM)

Phase 2 depends on a Phase 1 pool (the frozen `data/popqa_pool.jsonl`) or a hand-crafted experiment config in `scripts/experiments.py`.

### Requirements

- **GPU**: >= 80 GB VRAM (e.g. A100) for graph computation
- **CPU RAM**: >= 96 GB
- **Disk**: >= 200 GB
- **API keys**: `ANTHROPIC_API_KEY` or `OPENROUTER_API_KEY` (provider chosen during setup)
- **HuggingFace token**: `HF_TOKEN` (for downloading model weights)
- **Python**: >= 3.10

### Setup

```bash
cd circuit-oracle-dev
bash setup.sh
```

This creates a virtual environment, installs dependencies, prompts for your LLM provider and API keys (saved to `.env`), and downloads model weights. See [QUICKSTART.md](QUICKSTART.md) for detailed instructions.

### Usage

```bash
# All experiments
bash scripts/run.sh

# Single category
bash scripts/run.sh --category sport

# Only hallucinated entries
bash scripts/run.sh --label Hallucination

# Single experiment by slug
bash scripts/run.sh --slugs sport-michael-jordan

# With statistical control runs
bash scripts/run.sh --control-runs 10 --naive-runs 10

# Custom orchestrators
bash scripts/run.sh --orchestrators "openai/gpt-5.4" "minimax/minimax-m2.7"

# Quiet mode
bash scripts/run.sh --quiet
```

### CLI arguments

| Argument | Default | Description |
|----------|---------|-------------|
| `--dataset-file` | `scripts/popqa_dataset.json` | Path to frozen PopQA dataset |
| `--orchestrators` | opus-4.6, gpt-5.4, minimax-m2.7 | Orchestrator model IDs |
| `--subagent-model` | `openai/gpt-oss-120b` | Subagent model ID |
| `--provider` | `openrouter` | API provider (`anthropic` or `openrouter`) |
| `--slugs` | all | Filter by experiment slug |
| `--category` | all | Filter by category (`sport`, `place_of_birth`, `parent`) |
| `--label` | all | Filter by ground-truth label (`Correct` or `Hallucination`) |
| `--max-hops` | `12` | Max upstream hops per subagent |
| `--control-runs` | `1` | Number of independent control runs |
| `--naive-runs` | `1` | Number of independent naive control runs |
| `--quiet` | off | Suppress verbose output |

### Output

Results are saved to experiment directories. Each result includes three tiers of analysis:

1. **Oracle analysis**. Full circuit tools access, produces a hallucination score (0 to 10).
2. **Control analysis**. Text-only assessment, no circuit access.
3. **Naive control**. Oracle answers the question directly.

```text
exp/
  exp-hallucination-sport-michael-jordan-question/
    opus-4.6_gpt-oss-120b_2026-04-15T14-30-00/
      oracle_result.json
      circuit.svg
      report.md
```

## File Structure

```text
circuit-oracle-dev/
├── src/
│   ├── circuit_tracer/          # Self-contained copy of circuit-tracer
│   │   ├── graph.py, replacement_model.py
│   │   ├── attribution/, transcoder/, utils/
│   └── circuit_oracle/
│       ├── __init__.py          # Re-exports: RunConfig, ToolContext, LLMClient, etc.
│       ├── config.py            # ToolContext, RunConfig dataclasses
│       ├── llm_client.py        # Anthropic/OpenRouter unified client
│       ├── tool_schemas.py      # Tool JSON schemas for the agent
│       ├── graph_compute.py     # load_model, format_chat, compute_or_load_graph, generate_response
│       ├── query.py             # build_oracle_query (general + question modes)
│       ├── tools.py             # 5 tool functions (get_top_logits, inspect_feature, etc.)
│       ├── subagent.py          # Subagent tracing infrastructure
│       ├── orchestrator.py      # Main orchestrator agent loop
│       ├── control.py           # Control analysis + naive control
│       ├── viz.py               # SVG circuit diagram
│       └── saving.py            # Save results (JSON + SVG + report.md)
├── scripts/
│   ├── setup_phase1.sh          # Phase 1 local venv + .env setup (no CUDA, no weights)
│   ├── build_popqa_pool.py      # Phase 1 frozen PopQA pool builder
│   ├── run_direct_question.py   # Phase 1 probe entry point
│   ├── run_judgement.py         # Phase 1 judgement entry point
│   ├── plot_scaling_curves.py   # Phase 1 analysis entry point
│   ├── run_all.py               # Phase 2 PopQA experiment runner
│   ├── run.sh                   # Phase 2 shell wrapper
│   ├── experiments.py           # Phase 2 experiment config
│   └── download_weights.py      # Phase 2 model weight download
├── src/circuit_oracle/hallucination_scaling/  # Phase 1 package
├── setup.sh                     # Phase 2 one-time setup (venv, deps, weights)
├── pyproject.toml
└── .gitignore
```
