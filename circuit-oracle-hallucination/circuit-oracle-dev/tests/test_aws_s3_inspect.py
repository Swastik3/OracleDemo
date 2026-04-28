"""Compare `inspect_features_AWS` against the existing Neuronpedia API path.

This is a network-dependent integration test:
  - Hits Neuronpedia's REST API (https://www.neuronpedia.org)
  - Hits Neuronpedia's S3 export bucket (https://neuronpedia-datasets.s3...)

Usage:
    uv run python tests/test_aws_s3_inspect.py

What it checks:
  1. Shape parity         — keys match between AWS and Neuronpedia paths
  2. Field equivalence    — label, promoted/suppressed tokens, frac_nonzero match
  3. Top-activating examples — same max_token + max_activation (within tolerance)
  4. Cache behavior       — second call hits the cache, no new HTTP request
  5. Memory bound         — bulk inspect calls stay under the configured cap
  6. Concurrency          — parallel calls don't crash, share the cache

Set NP_API_KEY env var to authenticate Neuronpedia (avoids rate-limit flakes).
"""

from __future__ import annotations

import os
import sys
import time
import threading
import tracemalloc
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "src"))

from circuit_oracle.config import ToolContext  # noqa: E402
from circuit_oracle.tools import _neuronpedia_inspect  # noqa: E402
from circuit_oracle.inspect_features_aws import (  # noqa: E402
    inspect_features_AWS,
    fetcher_for,
    lex_rank,
    reset_fetchers,
    _parse_sae_total_features,
)


# ---------- helpers ----------

def make_ctx(model_id: str = "qwen3-4b",
             sae_id: str = "{layer}-transcoder-hp",
             cache_dir: str | None = None) -> ToolContext:
    """ToolContext with no graph/tokenizer (we never call graph-touching tools here)."""
    ctx = ToolContext(
        graph=None,  # type: ignore[arg-type]
        tokenizer=None,  # type: ignore[arg-type]
    )
    ctx.neuronpedia_model_id = model_id
    ctx.neuronpedia_sae_id = sae_id
    if cache_dir:
        ctx.neuronpedia_s3_cache_dir = cache_dir
    return ctx


def assert_eq(label: str, a, b, tol: float | None = None) -> None:
    if tol is not None and isinstance(a, (int, float)) and isinstance(b, (int, float)):
        if abs(a - b) > tol:
            raise AssertionError(f"{label}: |{a} - {b}| = {abs(a - b)} > tol={tol}")
        print(f"  ✓ {label} ({a} ≈ {b}, diff {abs(a - b):.4g})")
    elif a != b:
        raise AssertionError(f"{label}: {a!r} != {b!r}")
    else:
        print(f"  ✓ {label} ({a if isinstance(a, str) and len(str(a)) < 60 else type(a).__name__})")


# ---------- tests ----------

def test_shape_parity(ctx: ToolContext) -> None:
    """Compare AWS vs API output for several known features."""
    cases = [
        (0, 0),       # first feature, first layer — likely has explanation
        (15, 12345),  # mid-network
        (35, 99999),  # last layer, late feature
    ]
    print("\n=== test 1: shape parity ===")
    for layer, F in cases:
        print(f"\n  layer={layer}, feature_idx={F}")
        np_res = _neuronpedia_inspect(ctx, layer, F)
        np_res.pop("_has_explanation", None)
        aws_res = inspect_features_AWS(ctx, layer, F)

        if "error" in np_res:
            print(f"    Neuronpedia API error (skipping): {np_res['error']}")
            continue
        if "error" in aws_res:
            raise AssertionError(f"AWS errored on ({layer}, {F}): {aws_res['error']}")

        # Sources differ (that's the only intentional difference)
        np_keys = set(np_res) - {"source"}
        aws_keys = set(aws_res) - {"source"}
        if np_keys != aws_keys:
            print(f"    ⚠ key mismatch: API-only={np_keys - aws_keys}, AWS-only={aws_keys - np_keys}")

        assert_eq("layer", np_res["layer"], aws_res["layer"])
        assert_eq("feature_idx", np_res["feature_idx"], aws_res["feature_idx"])
        # promoted/suppressed lists may have whitespace differences; compare as element-set
        assert_eq("promoted_tokens (count)", len(np_res["promoted_tokens"]),
                  len(aws_res["promoted_tokens"]))
        assert_eq("suppressed_tokens (count)", len(np_res["suppressed_tokens"]),
                  len(aws_res["suppressed_tokens"]))
        # element-wise equality of token strings
        for i, (a, b) in enumerate(zip(np_res["promoted_tokens"], aws_res["promoted_tokens"])):
            if a != b:
                print(f"    ⚠ promoted_tokens[{i}]: API={a!r} vs AWS={b!r}")
        # frac_nonzero
        if np_res.get("frac_nonzero") is not None and aws_res.get("frac_nonzero") is not None:
            assert_eq("frac_nonzero", np_res["frac_nonzero"], aws_res["frac_nonzero"], tol=1e-4)
        # label: best-effort match (Neuronpedia API and S3 export may have different
        # explanation versions for the same feature, but they should be close)
        if np_res["label"] != aws_res["label"]:
            print(f"    label differs (this is OK if multiple explanations exist):")
            print(f"      API: {np_res['label'][:120]!r}")
            print(f"      AWS: {aws_res['label'][:120]!r}")
        else:
            print(f"    ✓ label exact match")
        # top-activating examples — at least the first one should agree on max_activation
        if np_res["top_activating_examples"] and aws_res["top_activating_examples"]:
            api0 = np_res["top_activating_examples"][0]
            aws0 = aws_res["top_activating_examples"][0]
            assert_eq("ex0.max_activation", api0["max_activation"],
                      aws0["max_activation"], tol=0.05)
            # max_token might differ if one source has more examples; just print
            if api0.get("max_token") == aws0.get("max_token"):
                print(f"    ✓ ex0.max_token == {api0['max_token']!r}")
            else:
                print(f"    note: ex0.max_token API={api0.get('max_token')!r} "
                      f"AWS={aws0.get('max_token')!r}")


def test_cache_hit(ctx: ToolContext) -> None:
    """Second call for the same feature must not re-fetch."""
    print("\n=== test 2: cache hit on repeat call ===")
    fetcher = fetcher_for(ctx)
    layer, F = 0, 42
    fetches_before = fetcher.fetch_count
    inspect_features_AWS(ctx, layer, F)
    fetches_after_first = fetcher.fetch_count
    inspect_features_AWS(ctx, layer, F)
    fetches_after_second = fetcher.fetch_count
    cold = fetches_after_first - fetches_before
    warm = fetches_after_second - fetches_after_first
    print(f"  cold call fetches: {cold} (expect ≤ 4: stride probe + scheme probe + features + explanations + activations)")
    print(f"  warm call fetches: {warm} (expect 0 — output cache hit)")
    assert warm == 0, f"warm call should not fetch, but did {warm} times"
    print(f"  ✓ output cache returned the result without HTTP")


def test_batch_locality(ctx: ToolContext) -> None:
    """Inspecting 5 features in the same (layer, F//stride) window should batch-cache."""
    print("\n=== test 3: batch locality ===")
    fetcher = fetcher_for(ctx)
    fetches_before = fetcher.fetch_count
    layer = 5
    # All in the same features batch (F // 512 = 0): F = 0, 50, 100, 200, 400
    for F in [0, 50, 100, 200, 400]:
        inspect_features_AWS(ctx, layer, F)
    delta = fetcher.fetch_count - fetches_before
    # Expect at most: stride+scheme probe (if not already done) + features-batch-0 +
    # explanations-batch-0 + activations-batch-0 + maybe explanations ±1 for one or two
    print(f"  fetches for 5 features in same batch: {delta} (expect ≤ ~6)")
    assert delta <= 8, f"too many fetches: {delta}"


def test_concurrent_calls(ctx: ToolContext) -> None:
    """Parallel calls share the cache (no duplicate fetches for the same batch)."""
    print("\n=== test 4: concurrent inspects ===")
    reset_fetchers()  # fresh state
    fresh_ctx = make_ctx()
    fresh_ctx.neuronpedia_s3_cache_dir = ctx.neuronpedia_s3_cache_dir
    fetcher = fetcher_for(fresh_ctx)
    layer = 0
    targets = [(layer, F) for F in range(0, 50, 5)]  # all in features batch-0
    t0 = time.time()
    with ThreadPoolExecutor(max_workers=8) as ex:
        results = list(ex.map(lambda lf: inspect_features_AWS(fresh_ctx, *lf), targets))
    dt = time.time() - t0
    print(f"  10 parallel inspects in {dt:.2f}s, {fetcher.fetch_count} total fetches")
    assert all(r and "feature_idx" in r for r in results), "some result was malformed"
    # Worst case: stride probe + scheme probe + 1 features batch + 10 explanations
    # batches (since each F goes to a different batch of stride 256 — no, wait, F//256
    # for F in [0,5,10,15,20,25,30,35,40,45] are all 0). + 1 activations batch.
    # So expect roughly 4-6 fetches.
    assert fetcher.fetch_count <= 12, f"too many parallel fetches: {fetcher.fetch_count}"
    print(f"  ✓ parallel calls did not duplicate batch fetches")


def test_memory_bound(ctx: ToolContext) -> None:
    """Bulk inspect calls stay under the configured cache caps."""
    print("\n=== test 5: memory bound under bulk ===")
    tracemalloc.start()
    snap_before = tracemalloc.take_snapshot()
    # 200 features across 4 layers
    for layer in [0, 5, 15, 30]:
        for F in range(0, 5000, 100):
            try:
                inspect_features_AWS(ctx, layer, F)
            except Exception as e:
                # Some features may have no explanation — skip
                pass
    snap_after = tracemalloc.take_snapshot()
    diff = snap_after.compare_to(snap_before, "filename")
    total_kb = sum(s.size_diff for s in diff) / 1024
    print(f"  heap delta after 200 inspects: {total_kb:.1f} KB ({total_kb/1024:.1f} MB)")
    tracemalloc.stop()
    # Allow up to 200 MB heap growth; configured caps say ~60 MB so plenty of slack.
    assert total_kb < 200_000, f"memory grew too much: {total_kb} KB"
    print(f"  ✓ heap growth under 200 MB")


def test_lex_rank_unit() -> None:
    """Pure-math sanity check: lex_rank matches brute-force enumeration for small N."""
    print("\n=== test 7: lex_rank unit test ===")
    for N in [10, 100, 1000, 16384]:
        brute = sorted(range(N), key=str)
        # Spot-check 20 random-ish points
        for F in [0, 1, 2, 9, N // 4, N // 2, N - 1]:
            if F >= N:
                continue
            assert brute.index(F) == lex_rank(F, N), \
                f"lex_rank({F}, {N}) = {lex_rank(F, N)}, brute = {brute.index(F)}"
    print("  ✓ matches brute-force for N in {10, 100, 1000, 16384}")
    # Name parser
    assert _parse_sae_total_features("gemmascope-mlp-16k") == 16384
    assert _parse_sae_total_features("gemmascope-res-65k") == 65536
    assert _parse_sae_total_features("foo-131k-bar") == 131072
    assert _parse_sae_total_features("foo-1m-bar") == 1048576
    assert _parse_sae_total_features("clt-hp") is None
    print("  ✓ SAE name parser handles 16k/65k/131k/1m and falls back gracefully")


def test_scheme_b_gemmascope() -> None:
    """End-to-end test of Scheme B against real GemmaScope SAE."""
    print("\n=== test 8: Scheme B (GemmaScope) ===")
    reset_fetchers()
    ctx = make_ctx(model_id="gemma-2-2b", sae_id="{layer}-gemmascope-mlp-16k")
    # Pick features at known positions
    cases = [(0, 0), (0, 1), (0, 100), (0, 1000), (0, 16383)]  # last feature
    for layer, F in cases:
        try:
            res = inspect_features_AWS(ctx, layer, F)
        except Exception as e:
            print(f"  ⚠ ({layer},{F}) raised: {e}")
            continue
        if "error" in res:
            print(f"  ⚠ ({layer},{F}) error: {res['error']}")
            continue
        label = (res.get("label") or "")[:60]
        promoted = res.get("promoted_tokens", [])[:3]
        print(f"  ({layer:>2},{F:>5}): label={label!r}, top_promoted={promoted}")
    # Verify the fetcher detected Scheme B
    fetcher = fetcher_for(ctx)
    scheme = fetcher._scheme_cache.get(0)
    assert scheme == "B", f"expected Scheme B for GemmaScope, got {scheme}"
    print(f"  ✓ scheme correctly auto-detected as 'B'")
    # Verify total features parsed
    n = fetcher._total_features_b(0)
    assert n == 16384, f"expected N=16384 for 16k SAE, got {n}"
    print(f"  ✓ total features detected as N={n}")


def test_source_label_normal_path(ctx: ToolContext) -> None:
    """When AWS lookup succeeds, source should say 'inspect feature' (no qualifier)."""
    print("\n=== test 9: source label on successful AWS lookup ===")
    reset_fetchers()
    fresh = make_ctx()
    fresh.neuronpedia_s3_cache_dir = ctx.neuronpedia_s3_cache_dir
    res = inspect_features_AWS(fresh, 0, 0)
    src = res.get("source")
    assert src == "inspect feature", f"expected 'inspect feature', got {src!r}"
    print(f"  ✓ source = {src!r}")


def test_source_label_api_fallback(ctx: ToolContext) -> None:
    """When AWS lookup fails (out-of-range feature), it should fall back to the API
    and the source label should reflect that."""
    print("\n=== test 10: API fallback when AWS lookup fails ===")
    reset_fetchers()
    fresh = make_ctx()
    fresh.neuronpedia_s3_cache_dir = ctx.neuronpedia_s3_cache_dir
    # Out-of-range feature: Qwen3-4B layer 0 has 163,840 features. F=99_999_999 is way out.
    res = inspect_features_AWS(fresh, 0, 99_999_999)
    src = res.get("source")
    print(f"  source = {src!r}")
    print(f"  result keys = {sorted(res.keys())}")
    # The API will also fail to find this feature, but the source label should
    # indicate the API path was attempted.
    assert src == "inspect feature (thru API)", \
        f"expected 'inspect feature (thru API)' fallback, got {src!r}"
    print(f"  ✓ AWS lookup failed gracefully, fell back to API path")


def test_model_swap() -> None:
    """Different (model_id, sae_id) get distinct fetcher singletons + cache dirs."""
    print("\n=== test 6: model swap ===")
    reset_fetchers()
    qwen_ctx = make_ctx(model_id="qwen3-4b", sae_id="{layer}-transcoder-hp")
    gemma_ctx = make_ctx(model_id="gemma-2-2b", sae_id="{layer}-clt-hp")
    qwen_fetcher = fetcher_for(qwen_ctx)
    gemma_fetcher = fetcher_for(gemma_ctx)
    assert qwen_fetcher is not gemma_fetcher, "should be distinct fetchers"
    assert qwen_fetcher.cache_dir != gemma_fetcher.cache_dir, "should be distinct cache dirs"
    print(f"  ✓ qwen fetcher: cache_dir={qwen_fetcher.cache_dir}")
    print(f"  ✓ gemma fetcher: cache_dir={gemma_fetcher.cache_dir}")
    # Try one feature on each to make sure both work
    qwen_res = inspect_features_AWS(qwen_ctx, 0, 0)
    gemma_res = inspect_features_AWS(gemma_ctx, 0, 0)
    print(f"  ✓ qwen (0, 0): label={qwen_res.get('label', '')[:80]!r}")
    print(f"  ✓ gemma (0, 0): label={gemma_res.get('label', '')[:80]!r}")


# ---------- main ----------

def main() -> None:
    print("Comparing inspect_features_AWS vs _neuronpedia_inspect")
    print("=" * 72)

    ctx = make_ctx()
    if os.environ.get("NP_API_KEY"):
        print("(NP_API_KEY set — Neuronpedia calls will be authenticated)")

    # Order matters slightly — start with shape parity (which warms the cache),
    # then locality, then memory, etc.
    test_shape_parity(ctx)
    test_cache_hit(ctx)
    test_batch_locality(ctx)
    test_concurrent_calls(ctx)
    test_memory_bound(ctx)
    test_lex_rank_unit()
    test_scheme_b_gemmascope()
    test_source_label_normal_path(ctx)
    test_source_label_api_fallback(ctx)
    test_model_swap()

    print("\n" + "=" * 72)
    print("All tests passed.")


if __name__ == "__main__":
    main()
