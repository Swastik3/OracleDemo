"""Subagent infrastructure for tracing paths through attribution circuits."""

import json

from .config import ToolContext
from .llm_client import LLMClient
from .tool_schemas import TOOLS, REPORT_FINDINGS_TOOL
from .tools import (
    get_top_logits,
    get_top_features,
    get_diff_specific_features,
    rank_segment_features,
    get_candidate_vote_tally,
    inspect_feature,
    get_upstream_features,
    build_circuit,
)


SUBAGENT_SYSTEM_PROMPT_TEMPLATE = """You are a circuit tracing subagent analyzing a target language model's internal circuits via its attribution graph.

Your task: {objective}

Starting point: L{layer}:F{feature_idx} at position {pos}

Instructions:
1. First, call inspect_feature on the starting feature (L{layer}, {feature_idx}) to understand what it represents.
2. Call get_upstream_features on the starting feature to find what feeds into it.
3. For the top 2-3 upstream features (by |edge_weight|), call inspect_feature to get their semantic labels, promoted tokens, and frac_nonzero.
4. Record each feature and connection you discover.
5. Pick the most important upstream feature(s) and repeat: call get_upstream_features to trace one more hop upstream.
6. Continue until you reach early layers (0-3) or token embedding nodes, edge weights become very small (<0.01), or you've done {max_hops} hops. Aim to reach token embedding nodes (Emb:) when possible, as these identify which specific input tokens drive the behavior.
7. When done, call report_findings with ALL the features and edges you discovered.

Prioritize features with:
- Large |edge_weight| (strong causal influence)
- Low frac_nonzero (the feature is specific in feature-space — but note that low frac_nonzero indicates specificity, NOT entity-specificity; a low-frac_nonzero feature can still encode a category rather than a particular entity)
- Labels semantically relevant to the objective (treat the autointerp label as a hypothesis; the top activating examples are the actual evidence of what the feature encodes)

IMPORTANT: You MUST end by calling report_findings. Your results are ONLY captured through report_findings — do not just write text."""


def _make_tool_dispatch(ctx: ToolContext):
    """Create a dispatch table mapping tool names to functions."""
    return {
        "get_top_logits": lambda args: get_top_logits(ctx, k=args.get("k", 5)),
        "get_top_features": lambda args: get_top_features(ctx, token=args["token"], k=args.get("k", 10)),
        "get_diff_specific_features": lambda args: get_diff_specific_features(
            ctx,
            pos=args["pos"],
            k=args.get("k", 10),
            min_layer=args.get("min_layer", 0),
            max_layer=args.get("max_layer", 999),
        ),
        "rank_segment_features": lambda args: rank_segment_features(
            ctx,
            seg_start=args["seg_start"],
            seg_end=args["seg_end"],
            k=args.get("k", 10),
            min_layer=args.get("min_layer", 20),
            max_layer=args.get("max_layer", 999),
        ),
        "get_candidate_vote_tally": lambda args: get_candidate_vote_tally(
            ctx,
            min_layer=args.get("min_layer", 20),
            top_k_per_pos=args.get("top_k_per_pos", 30),
        ),
        "inspect_feature": lambda args: inspect_feature(ctx, layer=args["layer"], feature_idx=args["feature_idx"]),
        "get_upstream_features": lambda args: get_upstream_features(
            ctx, layer=args["layer"], feature_idx=args["feature_idx"], pos=args["pos"], k=args.get("k", 5)
        ),
        "build_circuit": lambda args: build_circuit(nodes=args["nodes"], edges=args["edges"]),
    }


def execute_tool(ctx: ToolContext, name: str, args: dict):
    """Dispatch a tool call to the corresponding Python function."""
    dispatch = _make_tool_dispatch(ctx)
    if name not in dispatch:
        return {"error": f"Unknown tool: {name}"}
    try:
        return dispatch[name](args)
    except Exception as e:
        return {"error": f"{name} failed: {str(e)}"}


def trace_path_subagent(
    ctx: ToolContext,
    client: LLMClient,
    subagent_model: str,
    *,
    direction: str,  # unused: only "upstream" supported
    starting_layer: int,
    starting_feature_idx: int,
    starting_pos: int,
    objective: str,
    max_hops: int = 12,
    verbose: bool = True,
    label: str = "",
    excluded_tools: list[str] | None = None,
    progress=None,
):
    """Dispatch a subagent to trace a path through the circuit.

    Returns dict with discovered_features, discovered_edges, explanation, trace_log,
    and usage (token counts for the subagent).

    `excluded_tools` removes the named tools from the subagent's tool list (so
    the orchestrator can, e.g., run an "output-blind" trace by excluding
    get_top_logits / get_top_features).
    """
    # Subagent tools: investigation tools + report_findings (no build_circuit or trace_path_subagent)
    blocked = {"build_circuit", "trace_path_subagent"} | set(excluded_tools or [])
    subagent_tools = [t for t in TOOLS if t["name"] not in blocked]
    subagent_tools.append(REPORT_FINDINGS_TOOL)

    system = SUBAGENT_SYSTEM_PROMPT_TEMPLATE.format(
        objective=objective,
        layer=starting_layer,
        feature_idx=starting_feature_idx,
        pos=starting_pos,
        max_hops=max_hops,
    )

    messages = [
        {
            "role": "user",
            "content": (
                f"Begin tracing from L{starting_layer}:F{starting_feature_idx} at position "
                f"{starting_pos}. Objective: {objective}"
            ),
        }
    ]
    if not label:
        label = f"L{starting_layer}:F{starting_feature_idx}@{starting_pos}"

    trace_log = []
    max_turns = max_hops * 5
    report_retries = 0
    max_report_retries = 2

    # Track subagent token usage
    subagent_usage = {
        "model": subagent_model,
        "label": label,
        "objective": objective,
        "input_tokens": 0,
        "output_tokens": 0,
        "cache_creation_input_tokens": 0,
        "cache_read_input_tokens": 0,
    }

    if verbose:
        print(f"\n  [{label}] Starting: L{starting_layer}:F{starting_feature_idx} @ pos {starting_pos}")
        print(f"  [{label}] Objective: {objective}")

    for turn in range(max_turns):
        response = client.create_message(
            model=subagent_model,
            max_tokens=4096,
            system=system,
            tools=subagent_tools,
            messages=messages,
        )
        messages.append({"role": "assistant", "content": response.content})

        # Accumulate usage
        usage = response.usage
        subagent_usage["input_tokens"] += usage.input_tokens
        subagent_usage["output_tokens"] += usage.output_tokens
        subagent_usage["cache_creation_input_tokens"] += getattr(usage, "cache_creation_input_tokens", 0) or 0
        subagent_usage["cache_read_input_tokens"] += getattr(usage, "cache_read_input_tokens", 0) or 0

        if response.stop_reason == "end_turn":
            has_report = any(b.type == "tool_use" and b.name == "report_findings"
                            for b in response.content)
            if not has_report and report_retries < max_report_retries:
                report_retries += 1
                if verbose:
                    print(f"  [{label}] Ended without report_findings — nudging ({report_retries}/{max_report_retries}, turn {turn+1})")
                messages.append({"role": "user", "content":
                    "You ended without calling report_findings. You MUST call report_findings "
                    "now with all the features and edges you discovered so far. "
                    "Do not respond with text — call the report_findings tool."
                })
                continue
            text = next((b.text for b in response.content if b.type == "text"), "")
            if verbose:
                print(f"  [{label}] Ended without report_findings (turn {turn+1})")
            return {
                "warning": "Subagent ended without calling report_findings",
                "text": text,
                "trace_log": trace_log,
                "discovered_features": [],
                "discovered_edges": [],
                "explanation": text[:500],
                "usage": subagent_usage,
            }

        tool_results = []
        for block in response.content:
            if block.type == "tool_use":
                if block.name == "report_findings":
                    findings = block.input
                    nf = len(findings.get("discovered_features", []))
                    ne = len(findings.get("discovered_edges", []))
                    if verbose:
                        print(f"  [{label}] Done! Reported {nf} features, {ne} edges (turn {turn+1})")
                    return {
                        "discovered_features": findings.get("discovered_features", []),
                        "discovered_edges": findings.get("discovered_edges", []),
                        "explanation": findings.get("explanation", ""),
                        "trace_log": trace_log,
                        "usage": subagent_usage,
                    }
                result = execute_tool(ctx, block.name, block.input)
                trace_log.append({"tool": block.name, "input": block.input, "output": result})
                # For inspect_feature, surface which backend served the result
                # ("inspect feature" = S3, "inspect feature (thru API)" = S3
                # miss → REST fallback, "neuronpedia" = direct REST API).
                _source = None
                if block.name == "inspect_feature" and isinstance(result, dict):
                    _source = result.get("source")
                if verbose:
                    _src_suffix = f"  [source: {_source}]" if _source else ""
                    print(
                        f"  [{label} t{turn+1}] {block.name}"
                        f"({json.dumps(block.input, separators=(',',':'))[:80]})"
                        f"{_src_suffix}"
                    )
                if progress is not None:
                    try:
                        progress.emit(
                            "subagent_hop",
                            hop=turn + 1,
                            maxHops=max_turns,
                            tool=block.name,
                        )
                        if block.name == "inspect_feature" and isinstance(result, dict):
                            _feat_label = (result.get("label") or "")[:80]
                            progress.emit(
                                "feature_inspected",
                                layer=block.input.get("layer"),
                                featureIdx=block.input.get("feature_idx"),
                                featureLabel=_feat_label,
                                source=_source,
                            )
                    except Exception:
                        pass
                tool_results.append({
                    "type": "tool_result",
                    "tool_use_id": block.id,
                    "content": json.dumps(result),
                })

        messages.append({"role": "user", "content": tool_results})

    if verbose:
        print(f"  [{label}] Exceeded {max_turns} turns without reporting")
    return {
        "error": "Subagent exceeded max turns without reporting findings",
        "trace_log": trace_log,
        "discovered_features": [],
        "discovered_edges": [],
        "explanation": "",
        "usage": subagent_usage,
    }
