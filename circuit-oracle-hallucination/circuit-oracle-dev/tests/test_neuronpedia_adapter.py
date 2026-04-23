"""Sanity checks for the Neuronpedia->Graph adapter.

Runs against the committed fixture at tests/fixtures/sample_graph.json
(fetched from Neuronpedia's /api/graph/generate + presigned S3 download for
the prompt "The capital of France is").

No network calls, no LLM calls — just asserts that the adapter produces a
Graph-shaped object the tools can actually read from.

Usage:
    uv run python tests/test_neuronpedia_adapter.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

# Make `src/` importable when running the script directly.
REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "src"))

from circuit_oracle.config import ToolContext  # noqa: E402
from circuit_oracle.neuronpedia_graph import (  # noqa: E402
    graph_from_neuronpedia_json,
)
from circuit_oracle.tools import (  # noqa: E402
    build_circuit,
    get_top_features,
    get_top_logits,
    get_upstream_features,
)


FIXTURE = REPO_ROOT / "tests" / "fixtures" / "sample_graph.json"


class _DummyTokenizer:
    """Minimal tokenizer shim for the adapter test — decode-only.

    The adapter itself doesn't need a tokenizer; the tools need
    `tokenizer.decode(int)` for logit token rendering. Returning the integer
    as a string is enough to verify the plumbing.
    """

    def decode(self, ids, skip_special_tokens: bool = False) -> str:
        if isinstance(ids, int):
            return f"<id:{ids}>"
        try:
            return "".join(f"<id:{int(i)}>" for i in ids)
        except TypeError:
            return f"<id:{ids}>"


def main() -> int:
    raw = json.loads(FIXTURE.read_text())
    n_nodes = len(raw["nodes"])
    n_links = len(raw["links"])
    print(f"Fixture: {n_nodes} nodes, {n_links} links")

    graph = graph_from_neuronpedia_json(raw, tokenizer=None, model_id="qwen3-4b")

    # Shape assertions.
    n_features = int(graph.selected_features.numel())
    n_pos = graph.n_pos
    n_layers = graph.cfg.n_layers
    n_logits = int(graph.logit_tokens.numel())
    expected_N = n_features + n_layers * n_pos + n_pos + n_logits
    actual_N = int(graph.adjacency_matrix.shape[0])

    print(f"  n_features={n_features} n_pos={n_pos} n_layers={n_layers} n_logits={n_logits}")
    print(f"  adjacency_matrix shape={tuple(graph.adjacency_matrix.shape)} expected=({expected_N},{expected_N})")
    assert actual_N == expected_N, f"N mismatch: {actual_N} vs {expected_N}"
    assert graph.adjacency_matrix.shape[0] == graph.adjacency_matrix.shape[1], "adjacency not square"
    assert graph.active_features.shape == (n_features, 3), "active_features bad shape"
    assert graph.activation_values.shape == (n_features,), "activation_values bad shape"
    assert graph.logit_probabilities.numel() == n_logits
    assert graph.input_tokens.numel() == n_pos

    # Edge weights land where expected.
    nonzero = int((graph.adjacency_matrix != 0).sum().item())
    print(f"  adjacency non-zero entries: {nonzero} (of {n_links} input links)")
    assert nonzero > 0, "adjacency matrix is empty — no links landed"

    # Top-1 logit should correspond to the highest-prob Neuronpedia logit node.
    top_prob = float(graph.logit_probabilities[0].item())
    print(f"  top logit prob: {top_prob:.4f}")
    assert top_prob > 0.0

    # Now drive the actual tool entry points.
    ctx = ToolContext(graph=graph, tokenizer=_DummyTokenizer(), feature_source="neuronpedia")

    top_logits = get_top_logits(ctx, k=5)
    print(f"  get_top_logits(k=5): {top_logits}")
    assert isinstance(top_logits, list) and len(top_logits) > 0

    # Pick the top logit's token string and drive get_top_features against it.
    top_tok_str = top_logits[0]["token"]
    top_features = get_top_features(ctx, token=top_tok_str, k=5)
    print(f"  get_top_features top-5 for {top_tok_str!r}:")
    for row in top_features if isinstance(top_features, list) else []:
        print(f"    L{row['layer']:2d} feat={row['feature_idx']} pos={row['pos']} "
              f"act={row['activation']} Δlogit={row['direct_effect']}")
    assert isinstance(top_features, list), f"get_top_features returned: {top_features!r}"
    assert len(top_features) > 0

    # Trace one hop upstream from the top feature.
    f0 = top_features[0]
    upstream = get_upstream_features(
        ctx, layer=f0["layer"], feature_idx=f0["feature_idx"], pos=f0["pos"], k=5,
    )
    print(f"  get_upstream_features for L{f0['layer']}:{f0['feature_idx']}@pos{f0['pos']}:")
    for row in upstream if isinstance(upstream, list) else []:
        print(f"    {row}")
    assert isinstance(upstream, list), f"get_upstream_features returned: {upstream!r}"

    # build_circuit is pure validation — exercise it with a minimal-valid circuit.
    circuit = build_circuit(
        nodes=[
            {"id": "emb_pos0", "layer": 0, "features": []},
            {"id": "feat_mid", "layer": f0["layer"], "features": [f0["feature_idx"]]},
            {"id": "out", "layer": 36, "features": []},
        ],
        edges=[
            {"from": "emb_pos0", "to": "feat_mid"},
            {"from": "feat_mid", "to": "out"},
        ],
    )
    print(f"  build_circuit status: {circuit.get('status')}")
    assert circuit.get("status") == "circuit_saved"

    print("\nAll adapter checks passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
