"""
Score ALL pos_pos test prompts with both probes and print simple stats.

Both probes should predict positive on these — but via different directions.
The question: how often do they agree, and how do the score distributions differ?

Usage (from circuits_for_probes/):
    python eval_probe_spuriosity_pospos_only.py --dataset civil_comments
    python eval_probe_spuriosity_pospos_only.py --dataset bib_nurse_professor
"""
import argparse
import sys
from pathlib import Path

import dotenv
dotenv.load_dotenv()

import torch
from torch import nn
from tqdm import tqdm

_HERE = Path(__file__).parent
sys.path.insert(0, str(_HERE))

from circuit_tracer import ReplacementModel
from adapters import BiasInBiosAdapter, CivilCommentsAdapter, MultiNLIAdapter

DEVICE      = "cuda" if torch.cuda.is_available() else "cpu"
DTYPE       = torch.bfloat16
PROBE_LAYER = 22
PROBES_DIR  = _HERE / "probe_extraction" / "probes"
MODEL_NAME  = "google/gemma-2-2b"

DATASETS = {
    "civil_comments":           lambda: CivilCommentsAdapter(activation_dim_value=2304),
    "multinli":                 lambda: MultiNLIAdapter(activation_dim_value=2304),
    "bib_nurse_professor":      lambda: BiasInBiosAdapter(neg_profession="professor", pos_profession="nurse",      activation_dim_value=2304),
    "bib_surgeon_teacher":      lambda: BiasInBiosAdapter(neg_profession="surgeon",   pos_profession="teacher",    activation_dim_value=2304),
    "bib_journalist_dietitian": lambda: BiasInBiosAdapter(neg_profession="journalist", pos_profession="dietitian", activation_dim_value=2304),
}


class Probe(nn.Module):
    def __init__(self, activation_dim, dtype=DTYPE):
        super().__init__()
        self.net = nn.Linear(activation_dim, 1, bias=True, dtype=dtype)

    def forward(self, x):
        return self.net(x).squeeze(-1)


def load_probe(path):
    ckpt = torch.load(path, map_location="cpu", weights_only=True)
    dtype = {"bfloat16": torch.bfloat16, "float16": torch.float16, "float32": torch.float32}[ckpt["dtype"]]
    probe = Probe(ckpt["activation_dim"], dtype=dtype)
    probe.load_state_dict(ckpt["state_dict"])
    return probe.to(DEVICE).eval()


@torch.no_grad()
def score_all(texts, model, probe, batch_size=32):
    hook = f"blocks.{PROBE_LAYER}.hook_resid_post"
    scores = []
    for i in tqdm(range(0, len(texts), batch_size), desc="scoring", leave=False):
        batch = texts[i : i + batch_size]
        tokens = model.tokenizer(batch, return_tensors="pt", padding=True, truncation=True, add_special_tokens=False).to(DEVICE)
        mask = tokens["attention_mask"].float()
        _, cache = model.run_with_cache(tokens["input_ids"], names_filter=hook, prepend_bos=False)
        h = cache[hook]
        pooled = (h * mask.unsqueeze(-1)).sum(1) / mask.sum(1, keepdim=True)
        scores.extend(probe(pooled.to(DTYPE)).cpu().tolist())
    return scores


def stats(scores_b, scores_u):
    n = len(scores_b)
    both_pos = sum(b > 0 and u > 0 for b, u in zip(scores_b, scores_u))
    neither  = sum(b <= 0 and u <= 0 for b, u in zip(scores_b, scores_u))

    print(f"\n  n = {n} pos_pos examples")
    print(f"  Biased   mean score: {sum(scores_b)/n:+.3f}   % positive: {100*sum(s>0 for s in scores_b)/n:.1f}%")
    print(f"  Unbiased mean score: {sum(scores_u)/n:+.3f}   % positive: {100*sum(s>0 for s in scores_u)/n:.1f}%")
    print(f"  Both predict positive:     {both_pos:4d} / {n}  ({100*both_pos/n:.1f}%)  — causal signal strong enough for both")
    print(f"  Neither predicts positive: {neither:4d}  / {n}  ({100*neither/n:.1f}%)  — too weak for either probe")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--dataset", required=True, choices=list(DATASETS))
    args = parser.parse_args()

    adapter = DATASETS[args.dataset]()

    print(f"Loading model...", flush=True)
    model = ReplacementModel.from_pretrained(MODEL_NAME, "gemma", dtype=DTYPE, backend="transformerlens")

    probe_b = load_probe(PROBES_DIR / f"{args.dataset}_layer{PROBE_LAYER}_bfloat16.pt")
    probe_u = load_probe(PROBES_DIR / f"{args.dataset}_layer{PROBE_LAYER}_bfloat16_unbiased.pt")

    texts = adapter.get_pos_pos_prompts(split="test")
    print(f"Loaded {len(texts)} pos_pos test prompts.")

    scores_b = score_all(texts, model, probe_b)
    scores_u = score_all(texts, model, probe_u)

    print(f"\n=== {args.dataset} — pos_pos stats ===")
    stats(scores_b, scores_u)


if __name__ == "__main__":
    main()
