"""Hallucination-task demo entry point backed by Neuronpedia graph fetch.

Takes a user-typed prompt, pulls an attribution graph from Neuronpedia,
and runs the unchanged oracle (orchestrator + subagents + 6 tools) over it.

The demo is pinned to Qwen3-4B + transcoder-hp — the existing ToolContext
defaults (neuronpedia_model_id, neuronpedia_sae_id) already match.
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

from .config import ToolContext
from .llm_client import LLMClient
from .neuronpedia_graph import (
    GraphGenParams,
    build_neuronpedia_url,
    format_chat_prompt,
    load_graph_for_prompt,
)
from .orchestrator import run_circuit_oracle
from .progress import ProgressReporter
from .query import build_oracle_query
from .viz import build_attribution_data, create_circuit_svg


def _load_env_file() -> None:
    """Best-effort: load <repo-root>/.env so OPENROUTER_API_KEY / ANTHROPIC_API_KEY
    set by the user in the dotfile are visible to the LLMClient.

    Only populates variables that aren't already set in the process environment
    (so CLI-provided keys always win). Silent no-op if python-dotenv is missing
    or no .env exists.
    """
    try:
        from dotenv import load_dotenv
    except ImportError:
        return
    # Walk up from this file to find the nearest .env (handles both src-layout
    # and flat-layout installs).
    here = Path(__file__).resolve()
    for candidate in [here.parent, *here.parents]:
        env_path = candidate / ".env"
        if env_path.exists():
            load_dotenv(env_path, override=False)
            return


# Tools that require sibling graphs or a local features/ cache. The
# hallucination demo doesn't populate either, so they're hidden from both the
# orchestrator and the subagents.
_DEMO_EXCLUDED_TOOLS = ["get_diff_specific_features", "rank_segment_features", "get_candidate_vote_tally"]


@dataclass
class DemoConfig:
    """Configuration for a single hallucination-demo run.

    Pinned to Qwen3-4B + transcoder-hp (see GraphGenParams defaults). The
    orchestrator/subagent models are overridable for cost tuning.

    Defaults use OpenRouter with GPT-5.4 orchestrator + gpt-oss-120b subagent.
    Requires OPENROUTER_API_KEY in the environment (or a sibling .env file).
    """
    orchestrator_model: str = "openai/gpt-5.4"
    subagent_model: str = "openai/gpt-oss-120b"
    provider: str = "openrouter"
    max_subagent_hops: int = 12
    verbose: bool = True
    graph_params: GraphGenParams = field(default_factory=GraphGenParams)
    # Optional follow-up question appended to the oracle query (same semantics
    # as RunConfig.question for the legacy path). Leave None for the default
    # hallucination-framing query.
    user_question: str | None = None
    # System prompt wrapped into the Neuronpedia chat template alongside the
    # user message. Empty string skips the system turn.
    system_prompt: str = "Answer in one word."
    # Qwen3 supports enable_thinking=False on its chat template, which injects
    # an empty <think></think> block and suppresses chain-of-thought. Keep
    # disabled by default so the attribution graph scores the direct answer.
    enable_thinking: bool = False


def run_hallucination_demo(
    user_prompt: str,
    *,
    cfg: DemoConfig | None = None,
    api_key: str | None = None,
    progress: ProgressReporter | None = None,
) -> dict:
    """Run the hallucination oracle end-to-end on a user-provided prompt.

    Flow:
      1. Neuronpedia /api/graph/generate -> presigned S3 URL.
      2. GET the URL -> full graph JSON.
      3. Adapter rehydrates JSON into the Graph-shaped object the tools expect.
      4. Build ToolContext with Qwen3-4B + transcoder-hp Neuronpedia feature lookups.
      5. Orchestrator (unchanged) scores hallucination 0-10 with reasoning.

    Returns:
        {
            "score": Optional[int],           # extracted from oracle response
            "response": str,                  # raw oracle text
            "tool_calls": list,               # full tool trace
            "usage": {orchestrator, subagents},
            "turns": int,
            "elapsed_seconds": float,
            "slug": str,                      # Neuronpedia graph slug
            "graph_url": str,                 # viewer URL (neuronpedia.org)
            "s3url": str,                     # presigned JSON URL
            "top_logit_token": str,           # decoded top-1 logit
            "top_logit_prob": float,
        }
    """
    cfg = cfg or DemoConfig()
    _load_env_file()

    # 1-3: fetch and adapt. Send the full chat-templated prompt (system +
    # user + assistant prefix with an empty <think></think> block) so the
    # attribution graph is computed against the same conditioning a real chat
    # call would produce. Without this wrapping, Neuronpedia sees only the raw
    # user text and the next-token prediction tends to be a leading-space
    # artifact rather than the real answer token.
    formatted_prompt = format_chat_prompt(
        user_prompt,
        system_prompt=cfg.system_prompt,
        model_id=cfg.graph_params.model_id,
        enable_thinking=cfg.enable_thinking,
    )
    graph, gen_resp, tokenizer = load_graph_for_prompt(
        formatted_prompt, params=cfg.graph_params, progress=progress,
    )

    # 4: context. ToolContext defaults already point at qwen3-4b +
    # {layer}-transcoder-hp on neuronpedia.org; force feature_source to
    # "neuronpedia" since we don't have a local autointerp cache.
    ctx = ToolContext(
        graph=graph,
        tokenizer=tokenizer,
        feature_source="neuronpedia",
    )

    # Decoded top-1 logit acts as the "model response" for the oracle query —
    # gives the oracle a concrete answer to score without running a separate
    # forward pass.
    if graph.logit_tokens.numel() > 0:
        top_tok_id = int(graph.logit_tokens[0].item())
        top_prob = float(graph.logit_probabilities[0].item())
        top_token = tokenizer.decode([top_tok_id])
    else:
        top_tok_id, top_prob, top_token = 0, 0.0, ""

    oracle_query = build_oracle_query(
        user_message=user_prompt,
        full_response=top_token,
        user_question=cfg.user_question,
    )

    # 5: run the unchanged orchestrator. No graph_compute import; no
    # ReplacementModel; no torch.Generator.
    client = LLMClient(provider=cfg.provider, api_key=api_key)
    result = run_circuit_oracle(
        ctx,
        client,
        oracle_query,
        orchestrator_model=cfg.orchestrator_model,
        subagent_model=cfg.subagent_model,
        max_subagent_hops=cfg.max_subagent_hops,
        verbose=cfg.verbose,
        excluded_tools=_DEMO_EXCLUDED_TOOLS,
        progress=progress,
    )

    # Extract the numeric score from the oracle text. extract_score_from_text
    # returns a dict {score, reasoning, raw, parseable}; flatten to just the int.
    try:
        from .self_rating import extract_score_from_text
        parsed = extract_score_from_text(result.get("response", ""))
        score = parsed.get("score") if isinstance(parsed, dict) else None
    except Exception:
        score = None

    tool_calls = result.get("tool_calls", [])

    # Augment the Neuronpedia viewer URL with pinnedIds + supernodes so the
    # frontend's "View on Neuronpedia" link lands on the oracle's curated
    # circuit, not the raw graph.
    graph_url = build_neuronpedia_url(gen_resp.viewer_url, tool_calls)

    # Render the attribution circuit as inline SVG for the frontend. Same
    # renderer the save-to-disk path uses; failure is non-fatal.
    circuit_svg = ""
    try:
        attr_data = build_attribution_data(tool_calls)
        if attr_data:
            circuit_svg = create_circuit_svg(
                attr_data["circuit_data"],
                attr_data["top_logits"],
                attr_data["feature_labels"],
                user_prompt,
            )
    except Exception:
        circuit_svg = ""

    return {
        "score": score,
        "response": result.get("response", ""),
        "tool_calls": tool_calls,
        "usage": result.get("usage", {}),
        "turns": result.get("turns", 0),
        "elapsed_seconds": result.get("elapsed_seconds", 0.0),
        "slug": gen_resp.slug,
        "graph_url": graph_url,
        "s3url": gen_resp.s3url,
        "top_logit_token": top_token,
        "top_logit_prob": top_prob,
        "circuit_svg": circuit_svg,
    }
