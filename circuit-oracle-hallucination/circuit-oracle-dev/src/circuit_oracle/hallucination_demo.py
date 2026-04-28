"""Hallucination-task demo entry point backed by Neuronpedia graph fetch.

Takes a user-typed prompt, pulls an attribution graph from Neuronpedia,
and runs the unchanged oracle (orchestrator + subagents + 6 tools) over it.

The demo is pinned to Qwen3-4B + transcoder-hp — the existing ToolContext
defaults (neuronpedia_model_id, neuronpedia_sae_id) already match.
"""

from __future__ import annotations

import json
import logging
import os
from dataclasses import dataclass, field
from pathlib import Path

from .config import ToolContext
from .graph_upload import (
    GraphUploadError,
    UploadedGraph,
    delete_graph,
    upload_graph_json,
)
from .llm_client import LLMClient
from .neuronpedia_graph import (
    GraphGenParams,
    NEURONPEDIA_BASE_URL,
    build_neuronpedia_url,
    format_chat_prompt,
    graph_from_neuronpedia_json,
    load_graph_for_prompt,
    load_tokenizer,
    _hf_repo_for,
)
from .orchestrator import run_circuit_oracle
from .progress import ProgressReporter
from .query import build_oracle_query
from .viz import build_attribution_data, create_circuit_svg

logger = logging.getLogger(__name__)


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
    # {layer}-transcoder-hp; route inspect_feature through the S3
    # dataset bucket (Scheme A — sequential stride, covers transcoder-hp)
    # to skip the Neuronpedia REST API and its rate limits.
    ctx = ToolContext(
        graph=graph,
        tokenizer=tokenizer,
        feature_source="aws_s3",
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


def _coerce_graph_input(graph_json: dict | str) -> dict:
    """Accept either a parsed dict or a path to a JSON file."""
    if isinstance(graph_json, dict):
        return graph_json
    if isinstance(graph_json, (str, Path)):
        path = Path(graph_json)
        if path.exists():
            with path.open("r", encoding="utf-8") as f:
                return json.load(f)
        # Treat the string as raw JSON if it isn't a path.
        return json.loads(str(graph_json))
    raise TypeError(
        f"graph_json must be a dict or a path/JSON string, got {type(graph_json).__name__}"
    )


def run_oracle_from_uploaded_graph(
    graph_json: dict | str,
    question: str | None = None,
    *,
    cfg: DemoConfig | None = None,
    api_key: str | None = None,
    neuronpedia_api_key: str | None = None,
    progress: ProgressReporter | None = None,
    cleanup: bool = True,
) -> dict:
    """Run the hallucination oracle on a user-supplied attribution graph.

    This is the upload-side counterpart to `run_hallucination_demo`. Instead
    of asking Neuronpedia to compute a graph for a prompt, the caller hands
    in an already-computed graph (e.g. produced by running circuit-tracer
    locally on a custom prompt). We:

      1. Validate the JSON has the metadata fields Neuronpedia requires.
      2. Upload it via the 3-step `signed-put` -> S3 PUT -> `save-to-db`
         dance (see graph_upload.upload_graph_json).
      3. Adapt the JSON into a Graph-shaped object (same code path as
         the generate flow, just skipping the network round-trip).
      4. Build a ToolContext keyed on `metadata.scan` so `inspect_feature`
         resolves to the same source-set the uploaded graph was traced
         against.
      5. Run the unchanged orchestrator.
      6. Best-effort delete the uploaded graph (only if `cleanup=True`
         and Neuronpedia exposes the delete endpoint, which it does as
         `POST /api/graph/delete`).

    Args:
        graph_json: parsed dict, path to a `.json` file, or a raw JSON string.
        question: optional follow-up question to append to the oracle query.
                  Same semantics as `DemoConfig.user_question`.
        cfg: orchestrator/subagent model/provider knobs. The graph_params
             on `cfg` are ignored — model+source-set come from the JSON.
        api_key: LLM provider key (OpenRouter/Anthropic). Falls back to env.
        neuronpedia_api_key: Neuronpedia upload key. Falls back to
                             `NEURONPEDIA_API_KEY` env var; raises if neither
                             is set.
        progress: ProgressReporter for SocketIO event forwarding.
        cleanup: whether to delete the uploaded graph after the run.
                 Cleanup failures are logged as warnings (best-effort).

    Returns:
        Same dict shape as `run_hallucination_demo`, with two extras:
          - "uploaded_slug": slug we uploaded under (== metadata.slug).
          - "uploaded_model_id": model_id we registered against (== metadata.scan).
    """
    cfg = cfg or DemoConfig()
    _load_env_file()

    np_api_key = neuronpedia_api_key or os.environ.get("NEURONPEDIA_API_KEY")
    if not np_api_key:
        raise RuntimeError(
            "NEURONPEDIA_API_KEY is required to upload user-supplied graphs. "
            "Set it in the environment or pass `neuronpedia_api_key=...`."
        )

    graph_dict = _coerce_graph_input(graph_json)

    # Step 1: upload. Emits the same `graph_*` phases the generate path does
    # so the frontend's progress UI reuses its existing bindings.
    if progress is not None:
        progress.emit(
            "graph_generating",  # frontend already binds this label; reuse it.
            mode="upload",
            modelId=str(graph_dict.get("metadata", {}).get("scan", "")),
            slug=str(graph_dict.get("metadata", {}).get("slug", "")),
        )
    try:
        uploaded: UploadedGraph = upload_graph_json(
            graph_dict, api_key=np_api_key, base_url=NEURONPEDIA_BASE_URL,
        )
    except GraphUploadError as ex:
        logger.exception("Graph upload failed at step=%s", ex.step)
        raise

    if progress is not None:
        progress.emit(
            "graph_generated",
            slug=uploaded.slug,
            modelId=uploaded.model_id,
            viewerUrl=uploaded.viewer_url,
            uploaded=True,
        )

    # Step 2: load tokenizer and adapt the JSON into a Graph. This is a pure
    # in-process transform; no second download from S3.
    try:
        tokenizer = load_tokenizer(_hf_repo_for(uploaded.model_id))
    except ValueError:
        # Unknown model id -> caller has to extend _MODEL_ID_TO_HF_REPO. Fail
        # loud rather than guessing.
        if cleanup:
            _try_delete(uploaded, np_api_key)
        raise
    if progress is not None:
        progress.emit("tokenizer_loaded", repo=_hf_repo_for(uploaded.model_id))

    graph = graph_from_neuronpedia_json(
        graph_dict, tokenizer, model_id=uploaded.model_id,
    )
    if progress is not None:
        progress.emit(
            "graph_adapted",
            nFeatures=int(graph.selected_features.numel()),
            nPos=graph.n_pos,
            nLogits=int(graph.logit_tokens.numel()),
            nLayers=graph.cfg.n_layers,
        )

    # Step 3: ToolContext. Pin model_id from the uploaded graph so
    # inspect_feature looks up features under the right S3 prefix.
    ctx = ToolContext(
        graph=graph,
        tokenizer=tokenizer,
        feature_source="aws_s3",
        neuronpedia_model_id=uploaded.model_id,
    )

    # Decoded top-1 logit acts as the "model response" for the oracle query.
    if graph.logit_tokens.numel() > 0:
        top_tok_id = int(graph.logit_tokens[0].item())
        top_prob = float(graph.logit_probabilities[0].item())
        top_token = tokenizer.decode([top_tok_id])
    else:
        top_tok_id, top_prob, top_token = 0, 0.0, ""

    user_prompt = str(graph_dict.get("metadata", {}).get("prompt", "")) or graph.input_string
    oracle_query = build_oracle_query(
        user_message=user_prompt,
        full_response=top_token,
        user_question=question or cfg.user_question,
    )

    # Step 4: run the unchanged orchestrator.
    client = LLMClient(provider=cfg.provider, api_key=api_key)
    try:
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
    finally:
        if cleanup:
            _try_delete(uploaded, np_api_key)

    try:
        from .self_rating import extract_score_from_text
        parsed = extract_score_from_text(result.get("response", ""))
        score = parsed.get("score") if isinstance(parsed, dict) else None
    except Exception:
        score = None

    tool_calls = result.get("tool_calls", [])
    graph_url = build_neuronpedia_url(uploaded.viewer_url, tool_calls)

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
        "slug": uploaded.slug,
        "graph_url": graph_url,
        "s3url": uploaded.s3_url,
        "top_logit_token": top_token,
        "top_logit_prob": top_prob,
        "circuit_svg": circuit_svg,
        "uploaded_slug": uploaded.slug,
        "uploaded_model_id": uploaded.model_id,
    }


def _try_delete(uploaded: UploadedGraph, api_key: str) -> None:
    """Best-effort delete after a run. Never raises — cleanup is non-fatal."""
    try:
        delete_graph(
            model_id=uploaded.model_id,
            slug=uploaded.slug,
            api_key=api_key,
        )
        logger.info(
            "Deleted uploaded graph: model_id=%s slug=%s",
            uploaded.model_id, uploaded.slug,
        )
    except Exception as ex:  # noqa: BLE001
        logger.warning(
            "Failed to delete uploaded graph (best-effort cleanup) — leaving "
            "behind model_id=%s slug=%s putRequestId=%s. Error: %s",
            uploaded.model_id, uploaded.slug, uploaded.put_request_id, ex,
        )
