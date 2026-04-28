"""Configuration dataclasses for circuit oracle runs."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Literal


@dataclass
class ToolContext:
    """Runtime context passed to tool functions (replaces globals)."""
    graph: Any
    tokenizer: Any
    # Optional sibling graphs used by cross-graph-diff tools (e.g. base vs
    # taboo, biased vs unbiased probe). Tools that need them assert non-empty.
    sibling_graphs: list[Any] = field(default_factory=list)
    # Closed candidate set for classification-style tools (e.g. Taboo's
    # 20-word menu). Set by the host script, not passed through LLM args,
    # to prevent the orchestrator from hallucinating its own list.
    candidate_words: list[str] = field(default_factory=list)
    # {(layer, feature_idx) -> density in (0,1]} calibrated on a broader
    # baseline pool (e.g. base model across multiple prompts). Used by
    # segment-aggregation tools as an extra IDF multiplier so cross-prompt
    # scaffold features are stripped on top of same-prompt diff subtraction.
    base_feature_density: dict = field(default_factory=dict)
    neuronpedia_model_id: str = "qwen3-4b"
    neuronpedia_sae_id: str = "{layer}-transcoder-hp"
    # Base URL for Neuronpedia-shaped feature lookups. Override to point at a
    # local FastAPI shim (see scripts/autointerp_server.py) when the upstream
    # transcoder set isn't on Neuronpedia.
    neuronpedia_base_url: str = "https://www.neuronpedia.org"

    # inspect_feature selection mode:
    #   "auto"        — try Neuronpedia first, fall back to local autointerp on failure/empty.
    #   "neuronpedia" — Neuronpedia REST API only.
    #   "local"       — local autointerp only.
    #   "aws_s3"      — Neuronpedia's public S3 export (no API key, no rate limits).
    feature_source: Literal["auto", "neuronpedia", "local", "aws_s3"] = "auto"

    # Local autointerp config — required when feature_source != "neuronpedia".
    autointerp_features_dir: str | None = None
    autointerp_cache_dir: str | None = None
    autointerp_model: str = "minimax/minimax-m2.7"
    autointerp_api_key: str | None = None  # falls back to OPENROUTER_API_KEY env var

    # AWS S3 (Neuronpedia exports) source for inspect_feature. Reuses
    # neuronpedia_model_id and neuronpedia_sae_id for path construction so
    # swapping models is a one-field change (e.g. "qwen3-4b" + "{layer}-transcoder-hp"
    # → "gemma-2-2b" + "{layer}-clt-hp").
    neuronpedia_s3_bucket_url: str = "https://neuronpedia-datasets.s3.us-east-1.amazonaws.com"
    neuronpedia_s3_dataset_prefix: str = "v1"
    # "v1" = full inline-token activations (~6.7 MB/batch, only ~50 KB after
    # projection). "skip" = no top_activating_examples (saves all activation
    # traffic; useful when label + promoted/suppressed tokens are enough).
    neuronpedia_s3_activations_variant: Literal["v1", "skip"] = "v1"
    neuronpedia_s3_cache_dir: str | None = None  # default: ~/.cache/circuit-oracle/np-aws
    neuronpedia_s3_max_feature_batches: int = 256
    neuronpedia_s3_max_explanation_batches: int = 256
    neuronpedia_s3_max_activation_batches: int = 128
    neuronpedia_s3_max_output_cache: int = 4096
    neuronpedia_s3_http_timeout: float = 15.0
    neuronpedia_s3_concurrency: int = 16


@dataclass
class RunConfig:
    """Configuration for a single circuit oracle run."""
    prompt_name: str
    system_prompt: str
    user_message: str
    assistant_prefix: str = ""
    question: str | None = None  # if set, appended to oracle query to direct analysis
    experiment_prefix: str = "circuit"
    orchestrator_model: str = "claude-opus-4-6"
    subagent_model: str = "claude-sonnet-4-6"
    provider: str = "anthropic"
    max_subagent_hops: int = 12  # generous ceiling; subagents stop early when they reach early layers or edge weights decay
    model_name: str = "Qwen/Qwen3-4B"
    transcoder_name: str = "mwhanna/qwen3-4b-transcoders"
    graph_cache_dir: str = "weights/graphs"
    verbose: bool = True
