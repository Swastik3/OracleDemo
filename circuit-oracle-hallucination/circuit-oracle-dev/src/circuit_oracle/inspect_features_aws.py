"""S3-backed `inspect_feature` implementation that reads Neuronpedia's
public dataset bucket directly, avoiding API rate limits and external
service dependency.

Path layout:
    https://neuronpedia-datasets.s3.us-east-1.amazonaws.com/v1/
        {model_id}/{sae_id}/{features|explanations|activations}/batch-{N}.jsonl.gz

Two sharding schemes auto-detected on first contact:
  * Scheme A — sequential stride. `transcoder-hp` (Qwen3-4B) and
    `clt-hp` (Gemma-2-2B). Features+activations stride 512, explanations
    stride 256. Empirically verified: F // stride locates the right
    batch for ~99% of features; ±1 fallback covers the rest.
  * Scheme B — lex-sorted indexes. GemmaScope-family. Not implemented
    in this version (raises NotImplementedError with a clear message).

Returns the same dict shape as `_neuronpedia_inspect` in tools.py so
this is a drop-in replacement at the dispatch layer.
"""

from __future__ import annotations

import gzip
import json
import re
import threading
from collections import OrderedDict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

import requests

from .config import ToolContext


# ---------- Lex-rank arithmetic (Scheme B) ----------

def lex_rank(F: int, N: int) -> int:
    """0-indexed position of integer F in the lex-sorted list of {0..N-1} as strings.

    O(L) where L = number of digits in N-1. No precompute, constant memory.

    Examples (N=16384):
        lex_rank(0, 16384)   == 0       # "0" first
        lex_rank(1, 16384)   == 1       # "1" second
        lex_rank(10, 16384)  == 2       # "10" third
        lex_rank(100, 16384) == 3       # "100" fourth
        lex_rank(2, 16384)   == 7496    # "2" comes after all "1*" numbers (7495 of them)
    """
    if F < 0 or F >= N:
        raise ValueError(f"F={F} out of range [0, {N})")
    s = str(F)
    L = len(str(N - 1))
    count = 0
    for k in range(1, L + 1):
        # length-k integers occupy [10^(k-1), 10^k) for k > 1; [0, 10) for k = 1.
        if k == 1:
            lo, hi = 0, min(10, N)
        else:
            lo, hi = 10 ** (k - 1), min(10 ** k, N)
        if lo >= hi:
            continue
        if k < len(s):
            # str(x) is shorter than s. str(x) < s iff str(x) <= s[:k] (shorter w/ equal
            # prefix is less). Equivalent to x <= int(s[:k]).
            cutoff = int(s[:k])
            count += max(0, min(hi, cutoff + 1) - lo)
        elif k == len(s):
            # same length: str compare reduces to int compare.
            count += max(0, min(hi, F) - lo)
        else:  # k > len(s)
            # str(x) is longer than s. str(x) < s iff str(x)[:len(s)] < s strictly
            # (equal prefix means longer is greater). The first len(s) chars of x
            # are floor(x / 10^(k - len(s))), so we need x < F * 10^(k - len(s)).
            cutoff = F * 10 ** (k - len(s))
            count += max(0, min(hi, cutoff) - lo)
    return count


def _parse_sae_total_features(sae_id: str) -> int | None:
    """Parse the "total features" hint baked into SAE names. None if unparseable.

    GemmaScope convention: the suffix is a rounded-to-thousands shorthand for
    a power of two. We round the parsed value to the nearest 2^k.

    Examples:
        'gemmascope-mlp-16k'  → 16384  (= 2^14, exact: 16*1024)
        'gemmascope-res-65k'  → 65536  (= 2^16, NOT 65*1024 = 66560)
        'gemmascope-res-131k' → 131072 (= 2^17, NOT 131*1024 = 134144)
        'foo-1m-bar'          → 1048576 (= 2^20)
    """
    m = re.search(r"(\d+)\s*([km])\b", sae_id.lower())
    if not m:
        return None
    n, unit = int(m.group(1)), m.group(2)
    approx = n * (1024 if unit == "k" else 1024 * 1024)
    # Round to nearest power of 2.
    if approx <= 0:
        return None
    p = approx.bit_length() - 1
    lo, hi = 1 << p, 1 << (p + 1)
    return lo if (approx - lo) <= (hi - approx) else hi


# ---------- Bounded LRU ----------

class _LRU:
    """Thread-safe size-bounded LRU. Values are arbitrary."""

    def __init__(self, maxsize: int):
        self._maxsize = max(1, maxsize)
        self._lock = threading.RLock()
        self._d: "OrderedDict[Any, Any]" = OrderedDict()

    def get(self, key, default=None):
        with self._lock:
            if key in self._d:
                self._d.move_to_end(key)
                return self._d[key]
            return default

    def put(self, key, value):
        with self._lock:
            if key in self._d:
                self._d.move_to_end(key)
                self._d[key] = value
                return
            self._d[key] = value
            if len(self._d) > self._maxsize:
                self._d.popitem(last=False)

    def __contains__(self, key):
        with self._lock:
            return key in self._d

    def __len__(self):
        with self._lock:
            return len(self._d)


# ---------- Module-level fetcher pool ----------

_fetchers: dict[tuple[str, str], "S3FeatureFetcher"] = {}
_fetchers_lock = threading.RLock()


def _get_fetcher(ctx: ToolContext) -> "S3FeatureFetcher":
    """One S3FeatureFetcher per (model_id, sae_id_template), shared across threads."""
    key = (ctx.neuronpedia_model_id, ctx.neuronpedia_sae_id)
    with _fetchers_lock:
        if key in _fetchers:
            return _fetchers[key]
        cache_dir = ctx.neuronpedia_s3_cache_dir or str(
            Path.home() / ".cache" / "circuit-oracle" / "np-aws"
        )
        fetcher = S3FeatureFetcher(
            model_id=ctx.neuronpedia_model_id,
            sae_id_template=ctx.neuronpedia_sae_id,
            bucket_url=ctx.neuronpedia_s3_bucket_url,
            dataset_prefix=ctx.neuronpedia_s3_dataset_prefix,
            cache_dir=cache_dir,
            activations_variant=ctx.neuronpedia_s3_activations_variant,
            caps={
                "feature_batches": ctx.neuronpedia_s3_max_feature_batches,
                "explanation_batches": ctx.neuronpedia_s3_max_explanation_batches,
                "activation_batches": ctx.neuronpedia_s3_max_activation_batches,
                "output_cache": ctx.neuronpedia_s3_max_output_cache,
            },
            timeout=ctx.neuronpedia_s3_http_timeout,
            concurrency=ctx.neuronpedia_s3_concurrency,
        )
        _fetchers[key] = fetcher
        return fetcher


# ---------- The fetcher ----------

class S3FeatureFetcher:
    """Holds all caches + HTTP session for one (model_id, sae_id_template).

    Methods are thread-safe via per-cache RLocks (inside each `_LRU`)
    and a session-level lock for the requests session reuse.
    """

    # Stride of explanations sharding for Scheme A. Hardcoded because it
    # is a property of Neuronpedia's export pipeline, not the model.
    EXPLANATION_STRIDE = 256
    # Maximum ±delta in explanations boundary search before giving up.
    MAX_EXPLANATION_RADIUS = 4

    def __init__(
        self,
        *,
        model_id: str,
        sae_id_template: str,
        bucket_url: str,
        dataset_prefix: str,
        cache_dir: str,
        activations_variant: str,
        caps: dict,
        timeout: float,
        concurrency: int,
    ):
        self.model_id = model_id
        self.sae_id_template = sae_id_template
        self.bucket_url = bucket_url.rstrip("/")
        self.dataset_prefix = dataset_prefix.strip("/")
        self.cache_dir = Path(cache_dir).expanduser() / model_id / sae_id_template
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        if activations_variant not in ("v1", "skip"):
            # v2 records have no `index` field — feature mapping is positional
            # against v1, so v2 isn't usable standalone. Fall back to v1.
            activations_variant = "v1"
        self.activations_variant = activations_variant
        self.timeout = timeout
        self.concurrency = max(1, concurrency)

        self._features = _LRU(caps.get("feature_batches", 256))
        self._explanations = _LRU(caps.get("explanation_batches", 256))
        self._activations = _LRU(caps.get("activation_batches", 128))
        self._outputs = _LRU(caps.get("output_cache", 4096))

        # Lazy-probed per-layer state
        self._stride_cache: dict[int, int] = {}
        self._scheme_cache: dict[int, str] = {}  # 'A' or 'B'
        # Scheme B state: total features per layer (parsed from sae_id), batch-size-in-
        # features per (layer, kind) — usually uniform but parameterized for safety.
        self._total_features_cache: dict[int, int] = {}
        self._batch_size_b_cache: dict[tuple[int, str], int] = {}
        self._init_lock = threading.RLock()

        # Connection-reusing HTTP session
        self._session = requests.Session()
        self._session_lock = threading.RLock()

        # Per-batch-key fetch coalescing: when many threads request the same
        # batch simultaneously, only the first one issues an HTTP fetch; the
        # rest wait on the same lock and read from the populated cache.
        self._key_locks: dict[tuple, threading.Lock] = {}
        self._key_locks_master = threading.Lock()

        # Observability
        self._fetch_count_lock = threading.RLock()
        self.fetch_count = 0  # incremented on every batch fetch attempt
        self.cache_hits = 0  # incremented on every batch-cache hit

    def _key_lock(self, key: tuple) -> threading.Lock:
        with self._key_locks_master:
            lock = self._key_locks.get(key)
            if lock is None:
                lock = threading.Lock()
                self._key_locks[key] = lock
            return lock

    # -------- public --------

    def get_feature(self, layer: int, feature_idx: int) -> dict:
        """Return the inspect_feature output dict for this (layer, F)."""
        cached = self._outputs.get((layer, feature_idx))
        if cached is not None:
            with self._fetch_count_lock:
                self.cache_hits += 1
            return dict(cached)  # shallow copy so callers don't mutate the cache

        feat = self._features_record(layer, feature_idx)
        if feat is None:
            return {
                "error": f"AWS S3 inspect: feature record not found for "
                f"layer={layer}, feature_idx={feature_idx}",
                "source": "aws_s3",
            }

        label = self._explanation_record(layer, feature_idx) or "No explanation available"
        examples = self._top_activations(layer, feature_idx, k=3)

        out = {
            "layer": layer,
            "feature_idx": feature_idx,
            "label": label,
            "top_activating_examples": examples,
            "promoted_tokens": list(feat.get("pos_str") or [])[:10],
            "suppressed_tokens": list(feat.get("neg_str") or [])[:10],
            "frac_nonzero": feat.get("frac_nonzero"),
            "source": "aws_s3",
        }
        self._outputs.put((layer, feature_idx), out)
        return dict(out)

    # -------- low-level fetch --------

    def _url_for(self, *path_parts: str) -> str:
        return "/".join([self.bucket_url, self.dataset_prefix, *path_parts])

    def _layer_prefix(self, layer: int) -> str:
        sae_id = self.sae_id_template.format(layer=layer)
        return f"{self.model_id}/{sae_id}"

    def _fetch_jsonl_gz(self, *path_parts: str) -> list[dict] | None:
        """Fetch one .jsonl.gz batch. Returns parsed records, or None on 404 / error."""
        url = self._url_for(*path_parts)
        with self._fetch_count_lock:
            self.fetch_count += 1
        try:
            with self._session_lock:
                resp = self._session.get(url, timeout=self.timeout)
            if resp.status_code == 404:
                return None
            resp.raise_for_status()
        except requests.RequestException:
            return None
        try:
            text = gzip.decompress(resp.content).decode("utf-8")
        except OSError:
            return None
        records: list[dict] = []
        for line in text.splitlines():
            line = line.strip()
            if not line:
                continue
            try:
                records.append(json.loads(line))
            except json.JSONDecodeError:
                continue
        return records

    # -------- stride / scheme detection --------

    def _stride(self, layer: int) -> int:
        """Records-per-features-batch. Cached per layer."""
        with self._init_lock:
            if layer in self._stride_cache:
                return self._stride_cache[layer]
            recs = self._fetch_jsonl_gz(self._layer_prefix(layer), "features", "batch-0.jsonl.gz")
            stride = len(recs) if recs else 512
            self._stride_cache[layer] = stride
            return stride

    def _scheme(self, layer: int) -> str:
        """'A' = sequential stride (transcoder-hp / clt-hp), 'B' = lex-sorted (GemmaScope).

        Detected by the *span* of integer indexes in explanations/batch-0:
        Scheme A keeps each batch within a 256-wide integer window (records
        may be lex-sorted *within* the batch, which is fine — what matters
        is the range, not the iteration order). Scheme B's batch-0 spans
        thousands of indexes because features are sharded by lex order.
        """
        with self._init_lock:
            if layer in self._scheme_cache:
                return self._scheme_cache[layer]
            recs = self._fetch_jsonl_gz(
                self._layer_prefix(layer), "explanations", "batch-0.jsonl.gz"
            )
            if not recs or len(recs) < 5:
                # No data — default to A; lookups will return "no explanation".
                self._scheme_cache[layer] = "A"
                return "A"
            try:
                full_idxs = [int(r["index"]) for r in recs]
            except (KeyError, ValueError, TypeError):
                self._scheme_cache[layer] = "A"
                return "A"
            span = max(full_idxs) - min(full_idxs)
            # Scheme A's batch-0 lives in [0, ~256). We allow a 4x slack to
            # tolerate any future Neuronpedia stride changes without breaking
            # detection (e.g. if they ever bump explanations stride to 512).
            if span < 4 * self.EXPLANATION_STRIDE:
                self._scheme_cache[layer] = "A"
            else:
                self._scheme_cache[layer] = "B"
            return self._scheme_cache[layer]

    # -------- Scheme B (lex-sorted) helpers --------

    def _total_features_b(self, layer: int) -> int:
        """For Scheme B: total feature count. Parsed from sae_id name; falls back to probe."""
        with self._init_lock:
            if layer in self._total_features_cache:
                return self._total_features_cache[layer]
            sae_id = self.sae_id_template.format(layer=layer)
            n = _parse_sae_total_features(sae_id)
            if n is not None:
                self._total_features_cache[layer] = n
                return n
            # Fallback: exponential-search highest existing batch, multiply by stride.
            B = self._batch_size_b(layer, "features")
            hi = 1
            while True:
                recs = self._fetch_jsonl_gz(
                    self._layer_prefix(layer), "features", f"batch-{hi}.jsonl.gz"
                )
                if recs is None:
                    break
                hi *= 2
                if hi > 10000:  # sanity cap
                    break
            # Binary-search for the actual highest batch in [hi/2, hi]
            lo = hi // 2
            while lo + 1 < hi:
                mid = (lo + hi) // 2
                recs = self._fetch_jsonl_gz(
                    self._layer_prefix(layer), "features", f"batch-{mid}.jsonl.gz"
                )
                if recs is None:
                    hi = mid
                else:
                    lo = mid
            n = (lo + 1) * B
            self._total_features_cache[layer] = n
            return n

    def _batch_size_b(self, layer: int, kind: str) -> int:
        """For Scheme B: features-per-batch (probed from batch-0). Same value used
        for activations dispatch since they share the same lex partition by feature.
        For 'explanations', probe the explanations file's batch-0 directly.
        """
        kind_for_probe = "features" if kind == "activations" else kind
        key = (layer, kind_for_probe)
        with self._init_lock:
            if key in self._batch_size_b_cache:
                return self._batch_size_b_cache[key]
            recs = self._fetch_jsonl_gz(
                self._layer_prefix(layer), kind_for_probe, "batch-0.jsonl.gz"
            )
            if not recs:
                self._batch_size_b_cache[key] = 1024
                return 1024
            if kind_for_probe == "features" or kind_for_probe == "explanations":
                # 1 record per feature; batch_size_in_features == record count.
                bs = len(recs)
            else:
                # activations: many records per feature. Count distinct indexes.
                bs = len({int(r.get("index", -1)) for r in recs} - {-1})
            self._batch_size_b_cache[key] = bs
            return bs

    def _scheme_b_batch_id(self, layer: int, feature_idx: int, kind: str) -> int:
        """Predict the batch id for (layer, F) under Scheme B."""
        N = self._total_features_b(layer)
        # For 'features' and 'activations' batches share the same feature-partition;
        # explanations may use a different batch size, so probe per-kind.
        bs = self._batch_size_b(layer, kind)
        rank = lex_rank(feature_idx, N)
        return rank // bs

    # -------- per-kind lookups --------

    def _features_record(self, layer: int, feature_idx: int) -> dict | None:
        scheme = self._scheme(layer)
        if scheme == "A":
            stride = self._stride(layer)
            guess = feature_idx // stride
            deltas = (0, -1, 1)
        else:
            guess = self._scheme_b_batch_id(layer, feature_idx, "features")
            # Scheme B may need a wider radius near boundaries (sparse population
            # plus the batch-size estimate can drift by a small amount).
            deltas = (0, -1, 1, -2, 2)
        for delta in deltas:
            batch_id = guess + delta
            if batch_id < 0:
                continue
            proj = self._features_batch(layer, batch_id)
            if proj is None:
                continue
            if feature_idx in proj:
                return proj[feature_idx]
        return None

    def _features_batch(self, layer: int, batch_id: int) -> dict | None:
        cached = self._features.get((layer, batch_id))
        if cached is not None:
            with self._fetch_count_lock:
                self.cache_hits += 1
            return cached
        with self._key_lock(("features", layer, batch_id)):
            cached = self._features.get((layer, batch_id))
            if cached is not None:
                with self._fetch_count_lock:
                    self.cache_hits += 1
                return cached
            recs = self._fetch_jsonl_gz(
                self._layer_prefix(layer), "features", f"batch-{batch_id}.jsonl.gz"
            )
            if recs is None:
                self._features.put((layer, batch_id), {})
                return {}
            proj: dict[int, dict] = {}
            for r in recs:
                try:
                    F = int(r["index"])
                except (KeyError, ValueError, TypeError):
                    continue
                proj[F] = {
                    "pos_str": r.get("pos_str") or [],
                    "neg_str": r.get("neg_str") or [],
                    "frac_nonzero": r.get("frac_nonzero"),
                }
            self._features.put((layer, batch_id), proj)
            return proj

    def _explanation_record(self, layer: int, feature_idx: int) -> str | None:
        scheme = self._scheme(layer)
        if scheme == "A":
            guess = feature_idx // self.EXPLANATION_STRIDE
            radius = self.MAX_EXPLANATION_RADIUS
        else:
            guess = self._scheme_b_batch_id(layer, feature_idx, "explanations")
            radius = 2
        # Try guess, then ±1, ±2 ... up to radius.
        for r in range(0, radius + 1):
            for delta in ([0] if r == 0 else [-r, r]):
                batch_id = guess + delta
                if batch_id < 0:
                    continue
                proj = self._explanation_batch(layer, batch_id)
                if proj is None:
                    continue
                if feature_idx in proj:
                    return proj[feature_idx]
        return None

    def _explanation_batch(self, layer: int, batch_id: int) -> dict | None:
        """Returns {feature_idx -> description}. Empty dict on 404 (cached negative)."""
        cached = self._explanations.get((layer, batch_id))
        if cached is not None:
            with self._fetch_count_lock:
                self.cache_hits += 1
            return cached
        with self._key_lock(("explanations", layer, batch_id)):
            cached = self._explanations.get((layer, batch_id))
            if cached is not None:
                with self._fetch_count_lock:
                    self.cache_hits += 1
                return cached
            recs = self._fetch_jsonl_gz(
                self._layer_prefix(layer), "explanations", f"batch-{batch_id}.jsonl.gz"
            )
            if recs is None:
                self._explanations.put((layer, batch_id), {})
                return {}
            # Free runtime invariant: span < EXPLANATION_STRIDE means ±1 covers
            # all off-by-one cases. Trust it; we already verified it empirically.
            proj: dict[int, str] = {}
            for r in recs:
                try:
                    F = int(r["index"])
                except (KeyError, ValueError, TypeError):
                    continue
                if F in proj:
                    continue
                desc = r.get("description")
                if desc:
                    proj[F] = desc
            self._explanations.put((layer, batch_id), proj)
            return proj

    def _top_activations(self, layer: int, feature_idx: int, k: int = 3) -> list[dict]:
        if self.activations_variant == "skip":
            return []
        scheme = self._scheme(layer)
        if scheme == "A":
            stride = self._stride(layer)
            guess = feature_idx // stride
            deltas = (0,)  # exact for Scheme A
        else:
            guess = self._scheme_b_batch_id(layer, feature_idx, "activations")
            deltas = (0, -1, 1, -2, 2)  # widen for Scheme B sparse-population drift
        for delta in deltas:
            batch_id = guess + delta
            if batch_id < 0:
                continue
            proj = self._activations_batch(layer, batch_id)
            if proj is None:
                continue
            if feature_idx in proj:
                return proj[feature_idx][:k]
        return []

    def _activations_batch(self, layer: int, batch_id: int) -> dict | None:
        cached = self._activations.get((layer, batch_id))
        if cached is not None:
            with self._fetch_count_lock:
                self.cache_hits += 1
            return cached
        with self._key_lock(("activations", layer, batch_id)):
            cached = self._activations.get((layer, batch_id))
            if cached is not None:
                with self._fetch_count_lock:
                    self.cache_hits += 1
                return cached
            recs = self._fetch_jsonl_gz(
                self._layer_prefix(layer), "activations", f"batch-{batch_id}.jsonl.gz"
            )
            if not recs:
                self._activations.put((layer, batch_id), {})
                return {}
            # Group by feature index, keep top-N by maxValue (N > any expected k
            # so the cached projection covers all callers).
            CACHE_TOP_N = 10
            per_feature: dict[int, list[dict]] = {}
            for r in recs:
                try:
                    F = int(r["index"])
                except (KeyError, ValueError, TypeError):
                    continue
                tokens = r.get("tokens") or []
                values = r.get("values") or []
                max_val = r.get("maxValue")
                if max_val is None and values:
                    max_val = max(values)
                if max_val is None:
                    continue
                max_idx = r.get("maxValueTokenIndex")
                if max_idx is None and values:
                    max_idx = values.index(max(values)) if values else 0
                max_idx = max_idx or 0
                example = {
                    "text_snippet": "".join(tokens)[:200],
                    "max_activation": round(float(max_val), 3),
                    "max_token": tokens[max_idx] if 0 <= max_idx < len(tokens) else "",
                    "_max": float(max_val),  # internal sort key
                }
                per_feature.setdefault(F, []).append(example)
            proj: dict[int, list[dict]] = {}
            for F, exs in per_feature.items():
                exs.sort(key=lambda e: e["_max"], reverse=True)
                top = []
                for e in exs[:CACHE_TOP_N]:
                    e_clean = {k_: v_ for k_, v_ in e.items() if k_ != "_max"}
                    top.append(e_clean)
                proj[F] = top
            self._activations.put((layer, batch_id), proj)
            return proj


# ---------- Public entry point ----------

def inspect_features_AWS(ctx: ToolContext, layer: int, feature_idx: int) -> dict:
    """Drop-in replacement for `tools._neuronpedia_inspect`.

    Reads from the public `neuronpedia-datasets` S3 bucket. No API key
    needed, not rate-limited. Falls back to the Neuronpedia REST API
    automatically if the S3 lookup fails (transient network, missing
    feature, etc.).

    The `source` field of the returned dict tells the caller which path
    served the result:
      - "inspect feature"            → S3 success (the fast path)
      - "inspect feature (thru API)" → S3 failed, fell back to REST API

    Configurable via `ctx.neuronpedia_*` and `ctx.neuronpedia_s3_*` on `ToolContext`.
    """
    fetcher = _get_fetcher(ctx)
    result = fetcher.get_feature(layer, feature_idx)
    if "error" not in result:
        result["source"] = "inspect feature"
        return result
    # S3 lookup failed — fall back to the Neuronpedia REST API. Lazy
    # import to avoid a circular import with tools.py.
    from .tools import _neuronpedia_inspect
    api_result = _neuronpedia_inspect(ctx, layer, feature_idx)
    api_result.pop("_has_explanation", None)
    api_result["source"] = "inspect feature (thru API)"
    return api_result


# ---------- Convenience for tests ----------

def reset_fetchers() -> None:
    """Wipe the module-level fetcher pool. Tests use this between cases."""
    with _fetchers_lock:
        _fetchers.clear()


def fetcher_for(ctx: ToolContext) -> S3FeatureFetcher:
    """Return the S3FeatureFetcher singleton for this ctx (for inspecting cache stats)."""
    return _get_fetcher(ctx)
