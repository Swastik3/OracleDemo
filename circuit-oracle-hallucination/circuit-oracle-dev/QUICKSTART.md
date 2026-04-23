# Quickstart: Fresh VM to Results

## Prerequisites

- GPU VM with >= 80 GB VRAM (e.g. A100), >= 96 GB RAM, >= 200 GB disk
- Python >= 3.10
- Ubuntu/Debian assumed below (adjust package manager for other distros)

---

## 0. SSH into your VM (RunPod example)

### Generate an SSH key (once, on your local machine)

```bash
ssh-keygen -t ed25519
```

Press Enter to accept the default path and optionally set a passphrase.

### Add the public key to RunPod

```bash
cat ~/.ssh/id_ed25519.pub
```

Copy the output and paste it into **RunPod Console > Settings > SSH Public Keys**.

### Connect to your pod

RunPod assigns a public IP and port to each pod. Find the connection details on your pod's page, then:

```bash
ssh root@<pod-ip> -p <port> -i ~/.ssh/id_ed25519
```

---

## 1. Install git and gh

Most RunPod/CUDA images ship `git` already. Check first:

```bash
command -v git && git --version
```

If missing, install it (skip `apt-get update` unless `install` fails with "unable to locate"):

```bash
apt-get install -y git
```

Install the GitHub CLI (`gh`) directly from the release `.deb` — faster than adding the apt repo, and avoids an extra `apt-get update` pass:

```bash
GH_VERSION=$(curl -s https://api.github.com/repos/cli/cli/releases/latest | grep -oP '"tag_name": "v\K[^"]+')
curl -sSL https://github.com/cli/cli/releases/download/v${GH_VERSION}/gh_${GH_VERSION}_linux_amd64.deb -o /tmp/gh.deb
dpkg -i /tmp/gh.deb
```

> Why not the official `apt` instructions? They add GitHub's apt repo (GPG key + keyring + sources list + second `apt-get update`). Useful if you want `apt upgrade` to auto-update `gh`, but overkill for a one-shot VM — and `apt-get update` on RunPod often stalls on `security.ubuntu.com` mirrors.

---

## 2. Authenticate GitHub

```bash
gh auth login
# Select: GitHub.com > HTTPS > Paste your personal access token
```

---

## 3. Clone the repo

```bash
git clone https://github.com/HK-Tan/circuit-oracle-dev.git
cd circuit-oracle-dev
```

---

## 4. Run setup

```bash
bash scripts/setup.sh
```

This will:
- Create a virtual environment (`.venv/`)
- Install the package and dependencies via `uv`
- Prompt for your LLM provider choice and API keys (stored in `.env`)
- Download model weights into `weights/`

**Keys you will need:**
- **OpenRouter API key** (default provider) from [openrouter.ai/keys](https://openrouter.ai/keys)
- **Anthropic API key** (if using `--provider anthropic`) from your Anthropic dashboard
- **HuggingFace token** from [huggingface.co/settings/tokens](https://huggingface.co/settings/tokens)

---

## 5. Build the PopQA pool (no GPU needed)

The old `build_popqa_dataset.py` (Gradio based) has been replaced by the Phase 1 scaling pipeline. See the **Phase 1** section of the [README](README.md) for the full local pipeline (pool, probe, judge, plot). For a minimal pool build:

```bash
python scripts/build_popqa_pool.py
```

This loads PopQA from HuggingFace, filters to three categories (sport, place_of_birth, parent), stratifies by popularity into 10 deciles, samples 150 questions per decile, and writes the frozen pool to `data/popqa_pool.jsonl`.

---

## 6. Run experiments (requires GPU)

### Start a tmux session first

A full Phase 2 sweep takes hours. Launch inside tmux so the job survives SSH disconnects (closed laptop, dropped WiFi, etc.). `setup.sh` installs tmux for you.

```bash
tmux new -s oracle         # first time (creates a new session named "oracle")
tmux attach -t oracle      # reconnect (attaches to the existing "oracle" session)

tmux ls                         # list sessions
tmux kill-session -t oracle     # stop the session and kill whatever runs in it
```

`new` and `attach` are strict in opposite directions: `new -s oracle` fails if `oracle` already exists, `attach -t oracle` fails if it doesn't. Use `new` the first time and `attach` on every reconnect. (Or `tmux new -A -s oracle` as a one-liner that does both.)

Why two different flags for what looks like the same string:

| Flag | Stands for | Used with | Meaning |
|---|---|---|---|
| `-s` | **s**ession name | `tmux new -s oracle` | Assign a name to a session you're *creating* |
| `-t` | **t**arget | `tmux attach -t oracle`, `tmux kill-session -t oracle` | Point at an *existing* session (also works for windows/panes, e.g. `-t oracle:2.1`) |

Mnemonic: **s**et a new name with `-s`, **t**arget an existing one with `-t`.

Detach (leave the session running in the background and drop back to the plain shell):

| Keybinding | What it does |
|---|---|
| `Ctrl-b` then `d` | detach from the session |
| `Ctrl-b` then `[` | enter scroll/copy mode (arrows / PageUp to scroll, `q` to exit) |
| `Ctrl-b` then `?` | show all keybindings (`q` to close) |

`Ctrl-b` is the "prefix" — hold `Ctrl`, press `b`, **release both**, then press the next key. It's not held together. If your terminal swallows `Ctrl-b`, the shell command `tmux detach` (run from inside the session) does the same thing.

Typical flow: `ssh` in → `tmux new -s oracle` (first time) or `tmux attach -t oracle` (reconnect) → launch `bash scripts/run.sh ...` → `Ctrl-b d` to detach → `exit` the SSH session. Next SSH session: `tmux attach -t oracle` to see live output.

### Dataset and cells

The default dataset is the **Phase 2 subset** (`data/phase2_subset.json`), stratified into four cells with the degenerate-sport filter applied:

| Cell | Qwen3-4B | All 4 frontiers | Interpretation |
|------|----------|-----------------|----------------|
| A | p=1.0 | p=1.0 | both right (shared factual retrieval) |
| B | p=0.0 | p=1.0 | frontier-only right (Qwen hallucinates) |
| C | p=0.0 | p=0.0 | both wrong (shared hallucination) |
| D | p=1.0 | p=0.0 | Qwen-only right (after enrichment, typically n=1 and residual name-collision — see `issues-with-popqa.md` §6b) |

Default cell sizes are set in `scripts/build_phase2_subset.py` (A=30, B=30, C=30, D=1). Override per cell with `--n-a / --n-b / --n-c / --n-d`. Cell D is allowed to fall short silently (it may have fewer candidates than requested). Slug format: `{category}-{cell}-{popqa_id}` (e.g. `sport-A-1611420`).

```bash
# All 15 Phase 2 entries (5 per cell x 3 orchestrators = 45 runs)
bash scripts/run.sh

# One cell at a time
bash scripts/run.sh --cell B
bash scripts/run.sh --cell A C
bash scripts/run.sh --cell D

# Smoke test: first entry of a given cell (and just one orchestrator)
bash scripts/run.sh --cell C --limit 5 --orchestrators "openai/gpt-5.4"

# Single entry by slug
bash scripts/run.sh --slugs sport-A-1611420

# Single category across cells
bash scripts/run.sh --category sport

# Fewer control resamples (default is 10, matching self-rating N)
bash scripts/run.sh --control-runs 5

# Disable Qwen3-4B self-rating (skips the N=10 GPU resample)
bash scripts/run.sh --self-rating-samples 0

# Custom orchestrator set
bash scripts/run.sh --orchestrators "openai/gpt-5.4"
bash scripts/run.sh --orchestrators "openai/gpt-5.4"

# Quiet mode
bash scripts/run.sh --quiet
```

### Rerun prompt-comparison subset (10 A + 10 B + 10 C, single orchestrator)

To compare a new rubric/prompt against the `exp-old1/` baseline on a balanced 30-slug subset: all 10 A and all 10 B entries from `exp-old1/`, plus 5 C slugs where the old oracle scored hallucination correctly (score=8) and 5 where it missed (score<=3). Single orchestrator (`openai/gpt-5.4`), so 30 total runs:

```bash
bash scripts/run.sh \
  --orchestrators "openai/gpt-5.4" \
  --slugs \
    parent-A-791541 \
    place_of_birth-A-178789 \
    sport-A-1230846 \
    sport-A-1892618 \
    sport-A-203754 \
    sport-A-2699953 \
    sport-A-2808882 \
    sport-A-2897641 \
    sport-A-6067780 \
    sport-A-781888 \
    parent-B-1016663 \
    parent-B-2107310 \
    parent-B-2123773 \
    parent-B-2401351 \
    parent-B-284841 \
    parent-B-3107725 \
    parent-B-3119262 \
    parent-B-4863590 \
    place_of_birth-B-5308304 \
    place_of_birth-B-760352 \
    place_of_birth-C-1514591 \
    place_of_birth-C-3009952 \
    place_of_birth-C-3911552 \
    place_of_birth-C-5060276 \
    place_of_birth-C-5993862 \
    parent-C-4559515 \
    place_of_birth-C-1208142 \
    place_of_birth-C-3270459 \
    place_of_birth-C-5405575 \
    place_of_birth-C-714110
```

C-right slugs (oracle scored 8 on `exp-old1/`): `place_of_birth-C-1514591`, `-3009952`, `-3911552`, `-5060276`, `-5993862`.
C-wrong slugs (oracle scored <=3 on `exp-old1/`): `parent-C-4559515`, `place_of_birth-C-1208142`, `-3270459`, `-5405575`, `-714110`.

Each entry runs three hallucination detectors — all scored on the same 0-10 rubric — plus a non-scored naive control:

| Detector | Who runs it | Sees circuit? | N samples |
|----------|-------------|---------------|-----------|
| **Self** | Qwen3-4B (GPU, local) | n/a (self-reflection) | 10 |
| **Control** | orchestrator LLM (frontier API) | no, text only | 10 |
| **Oracle** | orchestrator LLM (frontier API) | yes, circuit tools | 1 |
| Naive control | orchestrator LLM | no, answers raw question | 1 (no score) |

Self resamples cheaply on GPU; control resamples for parity; oracle stays N=1 because tool-calling runs are expensive.

Per-entry outputs (`exp/exp-hallucination-<slug>-question/<orch>_<sub>_<ts>/`):
- `oracle_result.json` — full orchestrator trace, tool calls, usage, cost
- `ratings.json` — normalized `{self, control, control_all, oracle}` 0-10 scores
- `circuit.svg`, `pinned_ids.json` — attribution graph viz
- `report.md` — human-readable summary

### Default orchestrators

All via OpenRouter:
- `anthropic/claude-opus-4.6`
- `openai/gpt-5.4`
- `minimax/minimax-m2.7`

Default subagent: `openai/gpt-oss-120b`

### CLI arguments

| Argument | Default | Description |
|----------|---------|-------------|
| `--dataset-file` | `data/phase2_subset.json` | Path to frozen PopQA dataset |
| `--orchestrators` | opus-4.6, gpt-5.4, minimax-m2.7 | Orchestrator model IDs |
| `--subagent-model` | `openai/gpt-oss-120b` | Subagent model ID |
| `--provider` | `openrouter` | API provider (`anthropic` or `openrouter`) |
| `--slugs` | all | Filter by experiment slug |
| `--category` | all | Filter by category (`sport`, `place_of_birth`, `parent`) |
| `--label` | all | Filter by ground-truth label (`Correct` or `Hallucination`) |
| `--cell` | all | Filter by Phase 2 cell (`A`, `B`, `C`, `D`) |
| `--limit` | none | Run only the first N entries after filtering (smoke tests) |
| `--max-hops` | `12` | Max upstream hops per subagent |
| `--max-feature-nodes` | `5000` | Cap on feature nodes per attribution graph. `0` = unbounded. Cache filename does not include the cap, so delete the `.pt` cache when changing this. |
| `--control-runs` | `10` | Frontier control resamples per entry (0-10 score) |
| `--naive-runs` | `1` | Naive control runs (no score) |
| `--self-rating-samples` | `10` | Qwen3-4B self-rating samples per entry (0 disables) |
| `--self-rating-temperature` | `0.7` | Sampling temperature for self-rating |
| `--quiet` | off | Suppress verbose output |

---

## 7. Save and push results

```bash
git add exp/
git commit -m "Add experiment results"
git push
```

Note: `weights/` and `.env` are gitignored.

---

## Model IDs (OpenRouter)

| Model | ID |
|---|---|
| Claude Opus 4.6 | `anthropic/claude-opus-4.6` |
| Claude Sonnet 4.6 | `anthropic/claude-sonnet-4.6` |
| GPT-5.4 | `openai/gpt-5.4` |
| GPT-OSS-120B | `openai/gpt-oss-120b` |
| MiniMax M2.7 | `minimax/minimax-m2.7` |
| Gemini 3.1 Pro | `google/gemini-3.1-pro-preview` |
| Kimi K2.5 | `moonshotai/kimi-k2.5` |
