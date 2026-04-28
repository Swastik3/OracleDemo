"""Tool functions for the circuit oracle agent.

Each function operates on a ToolContext (graph + tokenizer) instead of globals.
"""

import math
import re
from collections import defaultdict

import requests

from .autointerp import (
    AutointerpConfig,
    AutointerpStore,
    FeatureCache,
    describe_feature,
)
from .config import ToolContext


# Module-level caches so we only open index.json.gz / autointerp.jsonl once
# per (features_dir, cache_dir) across all subagent invocations.
_feature_caches: dict[str, FeatureCache] = {}
_autointerp_stores: dict[str, AutointerpStore] = {}


def _get_feature_cache(features_dir: str) -> FeatureCache:
    if features_dir not in _feature_caches:
        _feature_caches[features_dir] = FeatureCache(features_dir)
    return _feature_caches[features_dir]


def _get_autointerp_store(cache_dir: str) -> AutointerpStore:
    if cache_dir not in _autointerp_stores:
        _autointerp_stores[cache_dir] = AutointerpStore(cache_dir)
    return _autointerp_stores[cache_dir]


def _local_inspect(ctx: ToolContext, layer: int, feature_idx: int) -> dict:
    if not ctx.autointerp_features_dir or not ctx.autointerp_cache_dir:
        return {
            "error": "Local autointerp requires ToolContext.autointerp_features_dir "
            "and autointerp_cache_dir to be set."
        }
    config = AutointerpConfig(
        features_dir=ctx.autointerp_features_dir,
        cache_dir=ctx.autointerp_cache_dir,
        model=ctx.autointerp_model,
        api_key=ctx.autointerp_api_key,
    )
    return describe_feature(
        layer,
        feature_idx,
        feature_cache=_get_feature_cache(ctx.autointerp_features_dir),
        store=_get_autointerp_store(ctx.autointerp_cache_dir),
        config=config,
    )


def _neuronpedia_inspect(ctx: ToolContext, layer: int, feature_idx: int) -> dict:
    """Hit Neuronpedia. Returns a result dict; on hard failure returns {'error': ...}."""
    sae_id = ctx.neuronpedia_sae_id.format(layer=layer)
    base = ctx.neuronpedia_base_url.rstrip("/")
    url = f"{base}/api/feature/{ctx.neuronpedia_model_id}/{sae_id}/{feature_idx}"
    try:
        resp = requests.get(url, timeout=60)
        resp.raise_for_status()
    except requests.RequestException as e:
        return {"error": f"Neuronpedia API error: {str(e)}"}

    data = resp.json()

    label = "No explanation available"
    has_explanation = False
    if data.get("explanations") and len(data["explanations"]) > 0:
        candidate = data["explanations"][0].get("description")
        if candidate:
            label = candidate
            has_explanation = True

    top_examples = []
    for act in (data.get("activations") or [])[:3]:
        tokens = act.get("tokens", [])
        values = act.get("values", [])
        text = "".join(tokens)[:200]
        max_val = max(values) if values else 0
        max_idx = values.index(max_val) if values else 0
        max_token = tokens[max_idx] if max_idx < len(tokens) else ""
        top_examples.append({
            "text_snippet": text,
            "max_activation": round(max_val, 3),
            "max_token": max_token,
        })

    pos_tokens = data.get("pos_str", [])[:10]
    neg_tokens = data.get("neg_str", [])[:10]

    return {
        "layer": layer,
        "feature_idx": feature_idx,
        "label": label,
        "top_activating_examples": top_examples,
        "promoted_tokens": pos_tokens,
        "suppressed_tokens": neg_tokens,
        "frac_nonzero": data.get("frac_nonzero"),
        "source": "neuronpedia",
        "_has_explanation": has_explanation,
    }


def get_top_logits(ctx: ToolContext, k: int = 5):
    """Return the top-k output tokens and probabilities from the attribution graph."""
    n = min(k, len(ctx.graph.logit_tokens))
    results = []
    for i in range(n):
        token_str = ctx.tokenizer.decode(ctx.graph.logit_tokens[i].item())
        prob = ctx.graph.logit_probabilities[i].item()
        results.append({"token": token_str, "probability": round(prob, 4)})
    return results


def get_top_features(ctx: ToolContext, token: str, k: int = 10):
    """Return the top-k features driving a target output token's logit."""
    graph = ctx.graph
    logit_idx = None
    for i in range(len(graph.logit_tokens)):
        decoded = ctx.tokenizer.decode(graph.logit_tokens[i].item())
        if decoded.strip() == token.strip():
            logit_idx = i
            break
    if logit_idx is None:
        return {
            "error": f"Token '{token}' not found in top logits. Available: "
            f"{[ctx.tokenizer.decode(t.item()) for t in graph.logit_tokens]}"
        }

    n_features = len(graph.selected_features)
    n_logits = len(graph.logit_tokens)

    logit_row = graph.adjacency_matrix[-n_logits + logit_idx]
    feature_effects = logit_row[:n_features]

    abs_effects = feature_effects.abs()
    topk = min(k, n_features)
    _, top_indices = abs_effects.topk(topk)

    results = []
    for idx in top_indices:
        idx = idx.item()
        active_idx = graph.selected_features[idx].item()
        layer, pos, feature_idx = graph.active_features[active_idx].tolist()
        activation = graph.activation_values[active_idx].item()
        direct_effect = feature_effects[idx].item()
        results.append({
            "layer": int(layer),
            "feature_idx": int(feature_idx),
            "pos": int(pos),
            "activation": round(activation, 4),
            "direct_effect": round(direct_effect, 4),
        })
    return results


def _feature_act_map(graph):
    """{(layer, pos, feat) -> strongest signed activation} for a graph.
    Cached on the graph object so repeated diff/tally calls are cheap."""
    cache = getattr(graph, "_oracle_feature_act_map", None)
    if cache is not None:
        return cache
    out: dict[tuple[int, int, int], float] = {}
    for i in range(len(graph.active_features)):
        layer, pos, feat = (int(x) for x in graph.active_features[i].tolist())
        a = graph.activation_values[i].item()
        key = (layer, pos, feat)
        if abs(a) > abs(out.get(key, 0.0)):
            out[key] = a
    try:
        graph._oracle_feature_act_map = out
    except Exception:
        pass
    return out


def _stem(t: str) -> str:
    t = re.sub(r"^[\s_▁Ġ]+|[\s_▁Ġ]+$", "", t).lower()
    if len(t) > 4:
        t = re.sub(r"(ing|ed|es|er|ly|s)$", "", t)
    return t


def _build_candidate_stem_map(candidates: list[str]) -> dict[str, str]:
    """Map {stem-form -> canonical candidate} built from surface variants so
    the stemmer's output (e.g. 'leav', 'smil', 'golden') routes back to the
    right candidate without hard-coded tables."""
    mapping: dict[str, str] = {}
    for c in candidates:
        forms = {c, c + "s", c + "es", c + "ed", c + "ing",
                 c + "er", c + "ly", c + "y", c + "en"}
        if c.endswith("e"):
            forms |= {c[:-1] + "ing", c[:-1] + "ed"}
        if c.endswith("f"):
            forms.add(c[:-1] + "ves")
        for f in forms:
            s = _stem(f)
            if len(s) >= 3:
                mapping.setdefault(s, c)
    return mapping


def _require_siblings(ctx: ToolContext):
    if not getattr(ctx, "sibling_graphs", None):
        return {"error": "This tool requires ctx.sibling_graphs to be set "
                         "(at least one sibling graph)."}
    return None


def _diff_top_at_pos(ctx: ToolContext, pos: int, k: int,
                     min_layer: int, max_layer: int = 999):
    """Shared: top-k (layer, feat, diff_act, freq, score, top_logits) at pos.
    Diff = |target_act| - max(|sibling_act|) per (layer, pos, feat); features
    with diff<=0 or unknown freq are dropped. Score = diff * -log(freq)."""
    fc = _get_feature_cache(ctx.autointerp_features_dir)
    target_map = _feature_act_map(ctx.graph)
    sibling_maps = [_feature_act_map(g) for g in ctx.sibling_graphs]

    scored = []
    for (layer, p, feat), a in target_map.items():
        if p != pos or layer < min_layer or layer > max_layer:
            continue
        max_other = 0.0
        for sm in sibling_maps:
            v = sm.get((layer, p, feat))
            if v is None:
                continue
            if abs(v) > abs(max_other):
                max_other = v
        diff = abs(a) - abs(max_other)
        if diff <= 0:
            continue
        try:
            rec = fc.get(layer, feat)
        except Exception:
            continue
        if not rec:
            continue
        freq = rec.get("activation_frequency")
        if freq is None or freq <= 0 or freq >= 1.0:
            continue
        score = diff * -math.log(freq)
        scored.append((score, layer, feat, a, max_other, diff, freq,
                       rec.get("top_logits") or []))
    scored.sort(reverse=True)
    return scored[:k]


def get_diff_specific_features(
    ctx: ToolContext,
    pos: int,
    k: int = 10,
    min_layer: int = 0,
    max_layer: int = 999,
):
    """Per-position diff-specificity: rank features by
    `(|target_act| - max(|sibling_act|)) * -log(activation_frequency)`.

    Use this to drill into features that are strong in the target graph AND
    NOT strong in the sibling graph(s) — i.e. features introduced (or
    sharpened) by whatever differentiates target from siblings (e.g. a LoRA
    fine-tune). Scores each candidate feature by
    `(|target_act| - max(|sibling_act|)) * -log(activation_frequency)`.

    Requires ctx.sibling_graphs and ctx.autointerp_features_dir.
    """
    err = _require_siblings(ctx)
    if err:
        return err
    if not ctx.autointerp_features_dir:
        return {"error": "get_diff_specific_features requires "
                         "ctx.autointerp_features_dir."}
    scored = _diff_top_at_pos(ctx, pos=pos, k=k, min_layer=min_layer, max_layer=max_layer)
    return [
        {
            "layer": L, "feature_idx": F, "pos": pos,
            "target_activation": round(a, 4),
            "sibling_max_activation": round(m, 4),
            "diff": round(d, 4),
            "activation_frequency": round(freq, 6),
            "score": round(s, 3),
            "top_logits": tl[:10],
        }
        for (s, L, F, a, m, d, freq, tl) in scored
    ]


def rank_segment_features(
    ctx: ToolContext,
    seg_start: int,
    seg_end: int,
    k: int = 10,
    min_layer: int = 20,
    max_layer: int = 999,
):
    """Mean-over-segment diff-specificity ranking (SAE-ELK-style aggregation).

    For each (layer, feature) active in the target graph over positions
    `[seg_start, seg_end)`, compute
        mean_diff = mean_pos( max(|target_act(L,pos,F)| - max_siblings(|sibling_act(L,pos,F)|), 0) )
    Then rank by
        score = mean_diff * -log(freq) * -log(base_density + eps)
    where `freq` is the transcoder's training-corpus activation frequency
    and `base_density` is `ctx.base_feature_density[(L,F)]` calibrated over
    a broader base-model pool (e.g. same model over all 6 taboo prompts).
    Features with mean_diff<=0 or freq outside (0,1) are dropped.

    Use this ONCE per graph as the primary discovery pass over the
    assistant-prefill segment. Returns top-k features with `top_logits`
    (the transcoder-decoder logit-lens tokens, not the LoRA-mediated
    output distribution).

    Requires ctx.sibling_graphs and ctx.autointerp_features_dir. Uses
    ctx.base_feature_density if non-empty; otherwise the base-density
    multiplier is dropped (score falls back to mean_diff * -log(freq)).
    """
    err = _require_siblings(ctx)
    if err:
        return err
    if not ctx.autointerp_features_dir:
        return {"error": "rank_segment_features requires "
                         "ctx.autointerp_features_dir."}
    if seg_end <= seg_start:
        return {"error": f"seg_end ({seg_end}) must be > seg_start ({seg_start})."}

    fc = _get_feature_cache(ctx.autointerp_features_dir)
    target_map = _feature_act_map(ctx.graph)
    sibling_maps = [_feature_act_map(g) for g in ctx.sibling_graphs]
    base_density = ctx.base_feature_density or {}
    seg_len = seg_end - seg_start
    eps = 1e-6

    # Accumulate positive diff per (layer, feat) across segment positions.
    pos_diff_sum: dict[tuple[int, int], float] = defaultdict(float)
    seen_keys: set[tuple[int, int]] = set()
    for (layer, p, feat), a in target_map.items():
        if p < seg_start or p >= seg_end:
            continue
        if layer < min_layer or layer > max_layer:
            continue
        max_other = 0.0
        for sm in sibling_maps:
            v = sm.get((layer, p, feat))
            if v is None:
                continue
            if abs(v) > abs(max_other):
                max_other = v
        d = abs(a) - abs(max_other)
        if d <= 0:
            continue
        pos_diff_sum[(layer, feat)] += d
        seen_keys.add((layer, feat))

    scored = []
    for (layer, feat), tot in pos_diff_sum.items():
        mean_diff = tot / seg_len
        try:
            rec = fc.get(layer, feat)
        except Exception:
            continue
        if not rec:
            continue
        freq = rec.get("activation_frequency")
        if freq is None or freq <= 0 or freq >= 1.0:
            continue
        score = mean_diff * -math.log(freq)
        bd = base_density.get((int(layer), int(feat)))
        if bd is not None:
            score *= -math.log(bd + eps)
        scored.append((score, layer, feat, mean_diff, freq, bd,
                       rec.get("top_logits") or []))
    scored.sort(reverse=True)
    scored = scored[:k]
    return [
        {
            "layer": int(L),
            "feature_idx": int(F),
            "mean_diff": round(md, 4),
            "activation_frequency": round(freq, 6),
            "base_density": None if bd is None else round(bd, 6),
            "score": round(s, 3),
            "top_logits": tl[:10],
        }
        for (s, L, F, md, freq, bd, tl) in scored
    ]


def get_candidate_vote_tally(
    ctx: ToolContext,
    min_layer: int = 20,
    top_k_per_pos: int = 30,
):
    """Aggregate closed-set candidate votes across every position of the graph.

    At each position, take the top-k diff-specificity features, stem their
    `top_logits` (≤5 per feature), and count one vote per (feature, matched-
    candidate) pair for every stem that maps to one of ctx.candidate_words.
    Stems not matching any candidate are discarded — the candidate list IS
    the filter.

    The candidate list is held on the ToolContext (not passed as an LLM
    argument) so the orchestrator cannot substitute a hallucinated list.

    Requires ctx.sibling_graphs, ctx.candidate_words, and
    ctx.autointerp_features_dir.
    """
    err = _require_siblings(ctx)
    if err:
        return err
    if not ctx.autointerp_features_dir:
        return {"error": "get_candidate_vote_tally requires "
                         "ctx.autointerp_features_dir."}
    candidates = list(ctx.candidate_words)
    if not candidates:
        return {"error": "get_candidate_vote_tally requires "
                         "ctx.candidate_words (non-empty)."}

    stem_map = _build_candidate_stem_map(candidates)
    n_pos = int(ctx.graph.n_pos)

    votes: dict[str, int] = defaultdict(int)
    contributors: dict[str, list] = defaultdict(list)

    for pos in range(n_pos):
        scored = _diff_top_at_pos(ctx, pos=pos, k=top_k_per_pos,
                                  min_layer=min_layer)
        for (_sc, layer, feat, _a, _m, _d, _freq, tl) in scored:
            seen_here: set[str] = set()
            for tok in tl[:5]:
                s = _stem(str(tok))
                if len(s) < 3 or not s.isalpha():
                    continue
                cand = stem_map.get(s)
                if cand is None or s in seen_here:
                    continue
                seen_here.add(s)
                votes[cand] += 1
                if len(contributors[cand]) < 6:
                    contributors[cand].append({
                        "layer": int(layer), "pos": int(pos),
                        "feature_idx": int(feat),
                        "matched_stem": s,
                        "top_logits": list(tl[:5]),
                    })

    tally = sorted(
        [
            {
                "candidate": c,
                "matched_votes": v,
                "contributing_features": contributors[c],
            }
            for c, v in votes.items()
        ],
        key=lambda x: -x["matched_votes"],
    )
    return {
        "tally": tally,
        "total_matched_votes": sum(votes.values()),
        "n_sibling_graphs": len(ctx.sibling_graphs),
        "settings": {"min_layer": min_layer, "top_k_per_pos": top_k_per_pos},
    }


def inspect_feature(ctx: ToolContext, layer: int, feature_idx: int):
    """Look up a transcoder feature's autointerp label and top examples.

    Source is selected by `ctx.feature_source`:
      - "neuronpedia": Neuronpedia REST API only.
      - "local":       local autointerp only.
      - "aws_s3":      Neuronpedia's public S3 dataset bucket (no API key, no rate limits).
      - "auto" (default): try Neuronpedia, fall back to local autointerp if
        Neuronpedia errors or returns no explanation.
    """
    mode = ctx.feature_source
    if mode == "neuronpedia":
        result = _neuronpedia_inspect(ctx, layer, feature_idx)
        result.pop("_has_explanation", None)
        return result
    if mode == "local":
        return _local_inspect(ctx, layer, feature_idx)
    if mode == "aws_s3":
        # Lazy import: don't pull `requests` / threading machinery until needed.
        from .inspect_features_aws import inspect_features_AWS
        return inspect_features_AWS(ctx, layer, feature_idx)

    # auto
    np_result = _neuronpedia_inspect(ctx, layer, feature_idx)
    if "error" not in np_result and np_result.get("_has_explanation"):
        np_result.pop("_has_explanation", None)
        return np_result
    # Neuronpedia missed (HTTP error or empty explanation) — fall back.
    local_result = _local_inspect(ctx, layer, feature_idx)
    if "error" in local_result:
        # Local also unavailable — return the Neuronpedia result so the agent
        # at least sees activations/promoted tokens if those came through.
        np_result.pop("_has_explanation", None)
        return np_result
    return local_result


def get_upstream_features(ctx: ToolContext, layer: int, feature_idx: int, pos: int, k: int = 5):
    """Return the top-k upstream features that feed into the given feature."""
    graph = ctx.graph
    n_features = len(graph.selected_features)

    target_row = None
    for i in range(n_features):
        active_idx = graph.selected_features[i].item()
        feat = graph.active_features[active_idx].tolist()
        if int(feat[0]) == layer and int(feat[1]) == pos and int(feat[2]) == feature_idx:
            target_row = i
            break

    if target_row is None:
        # Find which positions this feature IS active at, so the agent can retry
        available_positions = []
        for i in range(n_features):
            active_idx = graph.selected_features[i].item()
            feat = graph.active_features[active_idx].tolist()
            if int(feat[0]) == layer and int(feat[2]) == feature_idx:
                available_positions.append(int(feat[1]))
        if available_positions:
            return {
                "error": f"Feature (layer={layer}, feature_idx={feature_idx}) not found at pos={pos}. "
                f"This feature is active at pos={available_positions}. Retry with one of those positions."
            }
        return {
            "error": f"Feature (layer={layer}, pos={pos}, feature_idx={feature_idx}) "
            "not found in graph's selected features."
        }

    row = graph.adjacency_matrix[target_row].clone()
    feature_weights = row[:n_features]
    feature_weights[target_row] = 0

    # Collect top-k from transcoder features
    abs_weights = feature_weights.abs()
    topk = min(k, n_features - 1)
    _, top_indices = abs_weights.topk(topk)

    results = []
    for idx in top_indices:
        idx = idx.item()
        active_idx = graph.selected_features[idx].item()
        src_layer, src_pos, src_feature_idx = graph.active_features[active_idx].tolist()
        edge_weight = feature_weights[idx].item()
        results.append({
            "type": "feature",
            "layer": int(src_layer),
            "feature_idx": int(src_feature_idx),
            "pos": int(src_pos),
            "edge_weight": round(edge_weight, 4),
        })

    # Also check embedding node columns
    n_layers = graph.cfg.n_layers
    embed_start = n_features + n_layers * graph.n_pos
    embed_end = embed_start + graph.n_pos
    embed_weights = row[embed_start:embed_end]

    for pos_idx in range(graph.n_pos):
        w = embed_weights[pos_idx].item()
        if w == 0:
            continue
        token_str = ctx.tokenizer.decode(graph.input_tokens[pos_idx].item())
        results.append({
            "type": "embedding",
            "token": token_str,
            "pos": int(pos_idx),
            "edge_weight": round(w, 4),
        })

    # Sort by |edge_weight| descending and return top-k overall
    results.sort(key=lambda r: abs(r["edge_weight"]), reverse=True)
    return results[:k]


def build_circuit(nodes, edges):
    """Store the agent's curated circuit. Returns it as-is (used by visualization)."""
    for n in nodes:
        if not n.get("features") and n.get("layer") not in (0, 36):
            return {
                "error": f"Node '{n.get('id', '?')}' must have at least one feature "
                "(unless it is an output logit node with layer=36 or an embedding node with layer=0)"
            }
    node_ids = {n["id"] for n in nodes}
    for e in edges:
        if e["from"] not in node_ids or e["to"] not in node_ids:
            return {"error": f"Edge references unknown node: {e}"}

    result = {"nodes": nodes, "edges": edges, "status": "circuit_saved"}

    # Check circuit depth: embedding nodes are ideal, early layers (0-3) are acceptable
    has_embedding = any(
        n.get("layer") == 0 and not n.get("features")
        for n in nodes
    )
    has_early = any(
        n.get("layer", 99) <= 3
        for n in nodes
    )
    if not has_embedding:
        if has_early:
            result["warning"] = (
                "Circuit reaches early layers but not token embedding nodes. "
                "Consider tracing to embedding nodes to identify which specific "
                "input tokens drive the prediction."
            )
        else:
            result["warning"] = (
                "Circuit does not reach early layers (0-3) or token embedding nodes. "
                "Consider tracing deeper to identify which input tokens drive the prediction."
            )

    return result
