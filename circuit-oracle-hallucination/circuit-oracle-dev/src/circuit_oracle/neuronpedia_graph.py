"""Neuronpedia-backed graph loading.

Replaces the local transcoder + `circuit_tracer.attribute()` pipeline with a
single HTTP call to Neuronpedia's `/api/graph/generate`, a follow-up GET to the
returned presigned S3 URL, and an adapter that rehydrates the JSON into the
Graph shape the circuit-oracle tools expect.

This module is the only place that knows Neuronpedia's graph schema.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from functools import lru_cache
from types import SimpleNamespace
from urllib.parse import parse_qs, urlencode, urlparse, urlunparse

import requests
import torch


NEURONPEDIA_BASE_URL = "https://www.neuronpedia.org"


@dataclass
class GraphGenParams:
    """Parameters for the Neuronpedia graph-generation endpoint.

    Defaults are the values confirmed to work for Qwen3-4B + transcoder-hp.
    `qk_topk` is capped at 5 by the API.
    """
    model_id: str = "qwen3-4b"
    source_set: str = "transcoder-hp"
    slug: str = ""  # empty -> Neuronpedia auto-generates from prompt
    max_n_logits: int = 10
    desired_logit_prob: float = 0.95
    node_threshold: float = 0.8
    edge_threshold: float = 0.85
    max_feature_nodes: int = 5000
    qk_top_fraction: float = 0.5
    qk_topk: int = 5

    def to_body(self, prompt: str) -> dict:
        return {
            "prompt": prompt,
            "modelId": self.model_id,
            "sourceSetName": self.source_set,
            "slug": self.slug,
            "maxNLogits": self.max_n_logits,
            "desiredLogitProb": self.desired_logit_prob,
            "nodeThreshold": self.node_threshold,
            "edgeThreshold": self.edge_threshold,
            "maxFeatureNodes": self.max_feature_nodes,
            "qkTopFraction": self.qk_top_fraction,
            "qkTopk": self.qk_topk,
        }


@dataclass
class GraphGenResponse:
    s3url: str
    viewer_url: str
    slug: str
    num_nodes: int
    num_links: int


class NeuronpediaAPIError(RuntimeError):
    """Raised when /api/graph/generate returns a non-2xx."""
    def __init__(self, status_code: int, payload: dict | str):
        self.status_code = status_code
        self.payload = payload
        super().__init__(f"Neuronpedia generate failed ({status_code}): {payload}")


def generate_graph(
    prompt: str,
    *,
    params: GraphGenParams | None = None,
    base_url: str = NEURONPEDIA_BASE_URL,
    timeout: float = 300.0,
) -> GraphGenResponse:
    """POST /api/graph/generate and return the response envelope."""
    params = params or GraphGenParams()
    url = f"{base_url.rstrip('/')}/api/graph/generate"
    resp = requests.post(url, json=params.to_body(prompt), timeout=timeout)
    if resp.status_code != 200:
        try:
            payload = resp.json()
        except ValueError:
            payload = resp.text
        raise NeuronpediaAPIError(resp.status_code, payload)
    data = resp.json()
    viewer_url = data.get("url", "")
    # Neuronpedia's response does not include the slug as a dedicated field;
    # it is embedded in the viewer URL's `?slug=...` query param. Fall back
    # to stripping the .json suffix off the S3 filename.
    slug = data.get("slug") or ""
    if not slug and viewer_url:
        slug = parse_qs(urlparse(viewer_url).query).get("slug", [""])[0]
    if not slug:
        slug = data.get("s3url", "").rsplit("/", 1)[-1].removesuffix(".json")
    return GraphGenResponse(
        s3url=data["s3url"],
        viewer_url=viewer_url,
        slug=slug,
        num_nodes=data.get("numNodes", 0),
        num_links=data.get("numLinks", 0),
    )


def fetch_graph_json(s3url: str, *, timeout: float = 120.0) -> dict:
    """GET the presigned S3 URL and return the parsed graph JSON."""
    resp = requests.get(s3url, timeout=timeout)
    resp.raise_for_status()
    return resp.json()


@lru_cache(maxsize=4)
def load_tokenizer(hf_repo: str = "Qwen/Qwen3-4B"):
    """Load an HF AutoTokenizer. Cached per-repo. CPU-only, no model weights."""
    from transformers import AutoTokenizer
    return AutoTokenizer.from_pretrained(hf_repo)


_MODEL_ID_TO_HF_REPO = {
    "qwen3-4b": "Qwen/Qwen3-4B",
    "gemma-2-2b": "google/gemma-2-2b",
}


def _hf_repo_for(model_id: str) -> str:
    try:
        return _MODEL_ID_TO_HF_REPO[model_id]
    except KeyError:
        raise ValueError(
            f"No HF tokenizer mapping for Neuronpedia modelId={model_id!r}. "
            f"Add it to _MODEL_ID_TO_HF_REPO."
        )


def format_chat_prompt(
    user_prompt: str,
    *,
    system_prompt: str = "",
    model_id: str = "qwen3-4b",
    enable_thinking: bool = False,
    tokenizer=None,
) -> str:
    """Render the full chat-templated prompt sent to Neuronpedia.

    Applies the tokenizer's chat template with a system + user turn and the
    assistant generation prefix, so the attribution graph is computed with the
    same conditioning a real chat call would see. For Qwen3 we pass
    `enable_thinking=False` which injects an empty `<think></think>` block to
    suppress chain-of-thought. Tokenizers without that kwarg get a manual
    append as a fallback.
    """
    if tokenizer is None:
        tokenizer = load_tokenizer(_hf_repo_for(model_id))

    messages = []
    if system_prompt:
        messages.append({"role": "system", "content": system_prompt})
    messages.append({"role": "user", "content": user_prompt})

    try:
        rendered = tokenizer.apply_chat_template(
            messages,
            tokenize=False,
            add_generation_prompt=True,
            enable_thinking=enable_thinking,
        )
    except TypeError:
        rendered = tokenizer.apply_chat_template(
            messages,
            tokenize=False,
            add_generation_prompt=True,
        )
        if not enable_thinking and "<think>" not in rendered[-64:]:
            rendered += "<think>\n\n</think>\n\n"
    return rendered


# ---------------------------------------------------------------------------
# Adapter: Neuronpedia graph JSON -> Graph-shaped object the tools can consume.
# ---------------------------------------------------------------------------


class NeuronpediaGraph:
    """Duck-typed replacement for circuit_tracer.graph.Graph.

    Populated directly from Neuronpedia's JSON export. Carries only the fields
    the circuit-oracle tools read; no transcoder, no HookedTransformer.

    Field contract (matches the real Graph's downstream usage):
        input_string: str
        input_tokens: LongTensor[n_pos]
        n_pos: int
        active_features: LongTensor[n_active, 3]   rows of (layer, pos, feat_idx)
        activation_values: FloatTensor[n_active]
        selected_features: LongTensor[n_selected]  indices into active_features
        adjacency_matrix: FloatTensor[N, N]        [features, errors, embeds, logits]
        logit_tokens: LongTensor[n_logits]
        logit_probabilities: FloatTensor[n_logits]
        cfg: SimpleNamespace(n_layers=...)
        scan: str | None                            Neuronpedia source-set id
    """

    def __init__(
        self,
        *,
        input_string: str,
        input_tokens: torch.Tensor,
        active_features: torch.Tensor,
        activation_values: torch.Tensor,
        selected_features: torch.Tensor,
        adjacency_matrix: torch.Tensor,
        logit_tokens: torch.Tensor,
        logit_probabilities: torch.Tensor,
        n_layers: int,
        scan: str | None = None,
    ):
        self.input_string = input_string
        self.input_tokens = input_tokens
        self.n_pos = int(input_tokens.shape[0])
        self.active_features = active_features
        self.activation_values = activation_values
        self.selected_features = selected_features
        self.adjacency_matrix = adjacency_matrix
        self.logit_tokens = logit_tokens
        self.logit_probabilities = logit_probabilities
        self.cfg = SimpleNamespace(n_layers=n_layers)
        self.scan = scan


# Node-type strings as they appear in Neuronpedia's export.
_FEATURE_TYPE = "cross layer transcoder"
_ERROR_TYPE = "mlp reconstruction error"
_EMBED_TYPE = "embedding"
_LOGIT_TYPE = "logit"


# Qwen3-4B has 36 transcoder layers. If you add another model, extend this map.
_N_LAYERS_BY_MODEL = {
    "qwen3-4b": 36,
    "gemma-2-2b": 26,
}


def _parse_feature_node_id(node_id: str) -> tuple[int, int, int]:
    """'0_13068_1' -> (layer=0, feature_idx=13068, ctx_idx=1)."""
    parts = node_id.split("_")
    return int(parts[0]), int(parts[1]), int(parts[2])


def _parse_embed_node_id(node_id: str) -> tuple[int, int]:
    """'E_151645_0' -> (token_id=151645, ctx_idx=0)."""
    parts = node_id.split("_")
    return int(parts[1]), int(parts[2])


def graph_from_neuronpedia_json(
    data: dict,
    tokenizer=None,
    *,
    model_id: str | None = None,
) -> NeuronpediaGraph:
    """Rehydrate a Neuronpedia graph JSON into the Graph-shaped object the tools expect.

    The tools assume the adjacency matrix is laid out as
    [features, errors, embeds, logits] along BOTH axes. Neuronpedia ships a
    pruned graph (not all errors are present), so we pad the error block to the
    full n_layers*n_pos grid with zeros for absent entries.
    """
    metadata = data.get("metadata", {}) or {}
    scan = metadata.get("scan") or model_id
    model_id = model_id or scan or "qwen3-4b"
    n_layers = _N_LAYERS_BY_MODEL.get(model_id, 36)

    prompt_tokens = metadata.get("prompt_tokens") or []
    input_string = metadata.get("prompt", "")

    # Partition nodes by type.
    nodes = data.get("nodes") or []
    feature_nodes = [n for n in nodes if n["feature_type"] == _FEATURE_TYPE]
    error_nodes = [n for n in nodes if n["feature_type"] == _ERROR_TYPE]
    embed_nodes = [n for n in nodes if n["feature_type"] == _EMBED_TYPE]
    logit_nodes = [n for n in nodes if n["feature_type"] == _LOGIT_TYPE]

    # n_pos: prefer metadata, fall back to max ctx_idx across embed/feature nodes.
    if prompt_tokens:
        n_pos = len(prompt_tokens)
    else:
        n_pos = 1 + max(
            (n.get("ctx_idx", 0) for n in embed_nodes + feature_nodes),
            default=0,
        )

    # Sort logits by token_prob descending so logit_tokens[0] is the top prediction.
    logit_nodes.sort(key=lambda n: -float(n.get("token_prob") or 0.0))
    n_logits = len(logit_nodes)

    # Features retain their document order; selected_features is identity.
    n_features = len(feature_nodes)

    # Error block is padded to n_layers * n_pos (matches the original Graph layout).
    n_errors_padded = n_layers * n_pos

    # Dense index assignment.
    feature_row_by_nodeid: dict[str, int] = {}
    active_features_rows: list[tuple[int, int, int]] = []
    activation_values: list[float] = []
    for i, n in enumerate(feature_nodes):
        layer, feat_idx, ctx_idx = _parse_feature_node_id(n["node_id"])
        feature_row_by_nodeid[n["node_id"]] = i
        active_features_rows.append((layer, ctx_idx, feat_idx))
        activation_values.append(float(n.get("activation") or 0.0))

    # Error index = layer * n_pos + pos, within the padded error block.
    def _error_col(node: dict) -> int:
        layer = int(node["layer"])
        pos = int(node.get("ctx_idx") or 0)
        return n_features + layer * n_pos + pos

    error_row_by_nodeid: dict[str, int] = {
        n["node_id"]: _error_col(n) for n in error_nodes
    }

    # Embed block: one row per prompt position. Index by ctx_idx.
    embed_start = n_features + n_errors_padded
    embed_row_by_nodeid: dict[str, int] = {}
    input_token_ids = [0] * n_pos
    for n in embed_nodes:
        token_id, ctx_idx = _parse_embed_node_id(n["node_id"])
        if 0 <= ctx_idx < n_pos:
            embed_row_by_nodeid[n["node_id"]] = embed_start + ctx_idx
            input_token_ids[ctx_idx] = token_id

    # Logit block: sorted by token_prob desc, indexed by rank.
    logit_start = embed_start + n_pos
    logit_row_by_nodeid: dict[str, int] = {}
    logit_token_ids: list[int] = []
    logit_probs: list[float] = []
    for rank, n in enumerate(logit_nodes):
        logit_row_by_nodeid[n["node_id"]] = logit_start + rank
        logit_token_ids.append(int(n.get("feature") or 0))
        logit_probs.append(float(n.get("token_prob") or 0.0))

    # Unified lookup: node_id -> matrix index.
    node_to_idx: dict[str, int] = {}
    node_to_idx.update(feature_row_by_nodeid)
    node_to_idx.update(error_row_by_nodeid)
    node_to_idx.update(embed_row_by_nodeid)
    node_to_idx.update(logit_row_by_nodeid)

    N = n_features + n_errors_padded + n_pos + n_logits

    # Build the dense adjacency matrix from links.
    # Graph convention: rows = target nodes, cols = source nodes (see graph.py
    # docstring: "rows represent target nodes, while columns represent source
    # nodes"). Neuronpedia links are {source, target, weight}; scatter
    # weight into A[target, source].
    adjacency = torch.zeros(N, N, dtype=torch.float32)
    for link in data.get("links") or []:
        src_id = link.get("source")
        tgt_id = link.get("target")
        src = node_to_idx.get(src_id)
        tgt = node_to_idx.get(tgt_id)
        if src is None or tgt is None:
            # Link references a node we didn't partition (unknown type) —
            # safe to skip. Would be worth logging under verbose.
            continue
        adjacency[tgt, src] = float(link.get("weight") or 0.0)

    active_features_t = torch.tensor(active_features_rows, dtype=torch.long) if active_features_rows \
        else torch.zeros((0, 3), dtype=torch.long)
    activation_values_t = torch.tensor(activation_values, dtype=torch.float32)
    selected_features_t = torch.arange(n_features, dtype=torch.long)
    logit_tokens_t = torch.tensor(logit_token_ids, dtype=torch.long)
    logit_probs_t = torch.tensor(logit_probs, dtype=torch.float32)
    input_tokens_t = torch.tensor(input_token_ids, dtype=torch.long)

    return NeuronpediaGraph(
        input_string=input_string,
        input_tokens=input_tokens_t,
        active_features=active_features_t,
        activation_values=activation_values_t,
        selected_features=selected_features_t,
        adjacency_matrix=adjacency,
        logit_tokens=logit_tokens_t,
        logit_probabilities=logit_probs_t,
        n_layers=n_layers,
        scan=scan,
    )


def build_neuronpedia_url(base_viewer_url: str, tool_calls: list) -> str:
    """Augment a Neuronpedia viewer URL with `pinnedIds` + `supernodes` derived
    from the oracle's `build_circuit` output.

    Neuronpedia's graph viewer accepts:
        pinnedIds  = "L_F_P,L_F_P,..."          (comma-separated node IDs)
        supernodes = JSON array [[label, id1, id2, ...], ...]  (URL-encoded)

    Primary source is the last successful `build_circuit` call; if none was made,
    we fall back to the union of `discovered_features` across all
    `trace_path_subagent` calls (pins only, no supernodes). Returns
    `base_viewer_url` unchanged if there's nothing to pin.
    """
    if not base_viewer_url:
        return base_viewer_url

    supernodes_list: list[list[str]] = []
    pinned_ids: list[str] = []
    seen: set[str] = set()

    circuit = None
    for tc in tool_calls or []:
        if (
            tc.get("tool") == "build_circuit"
            and isinstance(tc.get("output"), dict)
            and "error" not in tc["output"]
        ):
            circuit = tc["output"]  # keep walking — last successful call wins

    if circuit and circuit.get("nodes"):
        for node in circuit["nodes"]:
            node_feat_ids: list[str] = []
            for feat in node.get("features", []) or []:
                if not isinstance(feat, dict):
                    continue
                try:
                    fid = f"{int(feat['layer'])}_{int(feat['feature_idx'])}_{int(feat['pos'])}"
                except (KeyError, TypeError, ValueError):
                    continue
                node_feat_ids.append(fid)
                if fid not in seen:
                    seen.add(fid)
                    pinned_ids.append(fid)
            if node_feat_ids:
                label = str(node.get("label") or node.get("id") or "supernode")
                supernodes_list.append([label, *node_feat_ids])
    else:
        for tc in tool_calls or []:
            if tc.get("tool") != "trace_path_subagent":
                continue
            out = tc.get("output")
            if not isinstance(out, dict):
                continue
            for feat in out.get("discovered_features") or []:
                if not isinstance(feat, dict):
                    continue
                try:
                    fid = f"{int(feat['layer'])}_{int(feat['feature_idx'])}_{int(feat.get('pos', 0))}"
                except (KeyError, TypeError, ValueError):
                    continue
                if fid not in seen:
                    seen.add(fid)
                    pinned_ids.append(fid)

    if not pinned_ids:
        return base_viewer_url

    parsed = urlparse(base_viewer_url)
    params = {k: v[0] for k, v in parse_qs(parsed.query, keep_blank_values=True).items()}
    params["pinnedIds"] = ",".join(pinned_ids)
    if supernodes_list:
        params["supernodes"] = json.dumps(supernodes_list, separators=(",", ":"))
    return urlunparse(parsed._replace(query=urlencode(params)))


def load_graph_for_prompt(
    prompt: str,
    *,
    params: GraphGenParams | None = None,
    base_url: str = NEURONPEDIA_BASE_URL,
    tokenizer=None,
    progress=None,
) -> tuple[NeuronpediaGraph, GraphGenResponse, object]:
    """One-shot helper: generate, fetch, adapt, and load the tokenizer.

    Returns (graph, gen_response, tokenizer).

    If `progress` (a ProgressReporter) is given, the loader emits phase events
    matching frontend/lib/oracleEvents.ts:
        graph_generating -> graph_generated -> graph_fetching
        -> tokenizer_loaded -> graph_adapted
    """
    params = params or GraphGenParams()

    if progress is not None:
        progress.emit(
            "graph_generating",
            prompt=prompt,
            modelId=params.model_id,
            sourceSet=params.source_set,
        )
    gen = generate_graph(prompt, params=params, base_url=base_url)
    if progress is not None:
        progress.emit(
            "graph_generated",
            slug=gen.slug,
            numNodes=gen.num_nodes,
            numLinks=gen.num_links,
            viewerUrl=gen.viewer_url,
        )
        progress.emit("graph_fetching", s3url=gen.s3url)

    raw = fetch_graph_json(gen.s3url)

    if tokenizer is None:
        tokenizer = load_tokenizer(_hf_repo_for(params.model_id))
        if progress is not None:
            progress.emit("tokenizer_loaded", repo=_hf_repo_for(params.model_id))

    graph = graph_from_neuronpedia_json(raw, tokenizer, model_id=params.model_id)
    if progress is not None:
        progress.emit(
            "graph_adapted",
            nFeatures=int(graph.selected_features.numel()),
            nPos=graph.n_pos,
            nLogits=int(graph.logit_tokens.numel()),
            nLayers=graph.cfg.n_layers,
        )
    return graph, gen, tokenizer
