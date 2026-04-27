"""Save run results: JSON, SVG, and markdown report."""

import json
import os
from datetime import datetime, timezone

from .viz import build_attribution_data, create_circuit_svg
from .llm_client import shorten_model_name
from .self_rating import extract_score_from_text


# ---------------------------------------------------------------------------
# Pricing ($ per million tokens)
# ---------------------------------------------------------------------------
# Cache read = 0.1× input price, cache write = 1.25× input price (Anthropic).
# Anthropic, Google, and OpenAI prices are stable across providers.
# Community/open model prices are OpenRouter listed rates as of March 2026
# and may differ from actual provider charges.
MODEL_PRICING = {
    # --- Anthropic native IDs (direct API) ---
    "claude-opus-4-6":   {"input":  5.00, "output": 25.00},
    "claude-sonnet-4-6": {"input":  3.00, "output": 15.00},
    "claude-haiku-4-5":  {"input":  1.00, "output":  5.00},
    # --- OpenRouter IDs ---
    # Anthropic models
    "anthropic/claude-opus-4.6":   {"input":  5.00, "output": 25.00},
    "anthropic/claude-sonnet-4.6": {"input":  3.00, "output": 15.00},
    "anthropic/claude-haiku-4.5":  {"input":  1.00, "output":  5.00},
    # Google models
    "google/gemini-3.1-pro-preview":        {"input": 2.00, "output": 12.00},
    "google/gemini-3-flash-preview":        {"input": 0.50, "output":  3.00},
    "google/gemini-3.1-flash-lite-preview": {"input": 0.25, "output":  1.50},
    # OpenAI models
    "openai/gpt-5.4":       {"input": 2.50, "output": 15.00},
    "openai/gpt-5.3-codex": {"input": 1.75, "output": 14.00},
    "openai/gpt-oss-120b":  {"input": 0.039, "output": 0.19},
    # Other models
    "moonshotai/kimi-k2.5":        {"input": 0.45,  "output": 2.20},
    "minimax/minimax-m2.5":        {"input": 0.295, "output": 1.20},
    "minimax/minimax-m2.7":        {"input": 0.30,  "output": 1.20},
    "deepseek/deepseek-v3.2":     {"input": 0.26,  "output": 0.38},
    "qwen/qwen3.5-397b-a17b":     {"input": 0.39,  "output": 2.34},
}

CACHE_READ_MULTIPLIER = 0.10   # cache reads cost 10% of input price
CACHE_WRITE_MULTIPLIER = 1.25  # cache writes cost 125% of input price


def compute_cost(usage: dict) -> float | None:
    """Compute dollar cost from a usage dict.

    Returns None if the model is not in MODEL_PRICING.
    """
    model = usage.get("model", "")
    pricing = MODEL_PRICING.get(model)
    if pricing is None:
        return None

    input_price = pricing["input"] / 1_000_000
    output_price = pricing["output"] / 1_000_000
    cache_read_price = input_price * CACHE_READ_MULTIPLIER
    cache_write_price = input_price * CACHE_WRITE_MULTIPLIER

    cost = (
        usage.get("input_tokens", 0) * input_price
        + usage.get("output_tokens", 0) * output_price
        + usage.get("cache_read_input_tokens", 0) * cache_read_price
        + usage.get("cache_creation_input_tokens", 0) * cache_write_price
    )
    return cost


# ---------------------------------------------------------------------------
# Process trace helpers
# ---------------------------------------------------------------------------

def _fmt_tool_input(tool: str, inp: dict) -> str:
    if tool == "inspect_feature":
        return f"L{inp.get('layer')}, F{inp.get('feature_idx')}"
    if tool == "get_upstream_features":
        return f"L{inp.get('layer')}:F{inp.get('feature_idx')}@{inp.get('pos')}, k={inp.get('k', 5)}"
    if tool == "get_top_features":
        return f'token="{inp.get("token", "")}", k={inp.get("k", 10)}'
    if tool == "get_top_logits":
        return f'k={inp.get("k", 5)}'
    return str(inp)[:80]


def _fmt_tool_output(tool: str, out) -> str:
    if isinstance(out, dict) and "error" in out:
        return f'❌ {str(out["error"])[:60]}'
    if tool == "inspect_feature":
        if isinstance(out, dict):
            return f'"{out.get("label", "?")[:70]}"'
    if tool == "get_upstream_features":
        if isinstance(out, list):
            if not out:
                return "no upstreams"
            top = out[0]
            if top.get("type") == "embedding":
                s = f'Emb:"{top.get("token")}"@{top.get("pos")} (w={top.get("edge_weight", 0):.2f})'
            else:
                s = f'L{top.get("layer")}:F{top.get("feature_idx")} (w={top.get("edge_weight", 0):.2f})'
            if len(out) > 1:
                s += f" +{len(out)-1} more"
            return s
    if tool == "get_top_logits":
        if isinstance(out, list):
            return ", ".join(f'"{e.get("token")}" ({e.get("probability", 0)*100:.0f}%)' for e in out[:3])
    if tool == "get_top_features":
        if isinstance(out, list) and out:
            top = out[0]
            return f'{len(out)} features; top: L{top.get("layer")}:{top.get("feature_idx")} de={top.get("direct_effect", 0):.3f}'
    return str(out)[:80]


def _build_process_trace(result: dict) -> str:
    """Build a ## Process Trace section from the flat tool_calls list."""
    tool_calls = result["tool_calls"]

    # Partition into phases:
    #   scout       = all direct calls before the first trace_path_subagent
    #   batches     = one or more consecutive groups of trace_path_subagent calls
    #   post        = direct calls after the last trace_path_subagent and before build_circuit
    #   build_call  = the build_circuit call
    scout_calls = []
    batches: list[list[dict]] = []
    post_calls = []
    build_call = None

    current_batch: list[dict] = []
    dispatched_any = False
    in_batch = False

    for tc in tool_calls:
        name = tc["tool"]
        if name == "trace_path_subagent":
            if not in_batch:
                if current_batch:  # flush any dangling post_calls into a previous post list
                    pass
                current_batch = []
                in_batch = True
            dispatched_any = True
            current_batch.append(tc)
        elif name == "build_circuit":
            if in_batch and current_batch:
                batches.append(current_batch)
                current_batch = []
                in_batch = False
            build_call = tc
        else:
            if in_batch and current_batch:
                batches.append(current_batch)
                current_batch = []
                in_batch = False
            if not dispatched_any:
                scout_calls.append(tc)
            else:
                post_calls.append(tc)

    if in_batch and current_batch:
        batches.append(current_batch)

    lines = ["## Process Trace\n"]

    # --- SCOUT ---
    if scout_calls:
        # Group consecutive inspect_feature calls to keep table compact
        grouped: list[tuple[str, list[dict]]] = []
        for tc in scout_calls:
            if grouped and grouped[-1][0] == tc["tool"] == "inspect_feature":
                grouped[-1][1].append(tc)
            else:
                grouped.append((tc["tool"], [tc]))

        lines.append("### Scout\n")
        lines.append("| # | Tool | Summary |")
        lines.append("|---|------|---------|")
        row = 0
        for tool, group in grouped:
            if tool == "inspect_feature" and len(group) > 1:
                row += 1
                labels_str = ", ".join(
                    f'L{tc["input"].get("layer")}:{tc["input"].get("feature_idx")}' for tc in group
                )
                lines.append(f"| {row} | `inspect_feature` ×{len(group)} | {labels_str} |")
            else:
                for tc in group:
                    row += 1
                    lines.append(f"| {row} | `{tc['tool']}` | {_fmt_tool_output(tc['tool'], tc['output'])} |")
        lines.append("")

    # --- DISPATCH BATCHES ---
    for batch_idx, batch in enumerate(batches):
        batch_label = "Dispatch" if batch_idx == 0 else f"Re-dispatch (round {batch_idx + 1})"
        lines.append(f"### {batch_label}: {len(batch)} subagent(s) (concurrent)\n")
        lines.append("| Label | Node | Outcome | Features | Edges | Objective |")
        lines.append("|-------|------|---------|----------|-------|-----------|")
        for tc in batch:
            inp = tc["input"]
            out = tc["output"]
            sa_label = tc.get("label") or inp.get("label") or f"L{inp['starting_layer']}:F{inp['starting_feature_idx']}@{inp['starting_pos']}"
            node = f"L{inp['starting_layer']}:F{inp['starting_feature_idx']}@{inp['starting_pos']}"
            obj = inp.get("objective", "")
            obj_short = obj[:80] + ("…" if len(obj) > 80 else "")
            if "error" in out:
                outcome = "❌ error"
                nf = ne = "—"
            elif "warning" in out:
                usage_turns = out.get("usage", {})
                # infer turn count from trace_log length
                tlog = out.get("trace_log", [])
                outcome = f"❌ no report ({len(tlog)} tool calls)"
                nf = ne = "—"
            else:
                nf = len(out.get("discovered_features", []))
                ne = len(out.get("discovered_edges", []))
                outcome = f"✅ reported"
            lines.append(f"| {sa_label} | `{node}` | {outcome} | {nf} | {ne} | {obj_short} |")
        lines.append("")

        # Per-subagent collapsible tool traces
        for tc in batch:
            inp = tc["input"]
            out = tc["output"]
            sa_label = tc.get("label") or inp.get("label") or f"L{inp['starting_layer']}:F{inp['starting_feature_idx']}@{inp['starting_pos']}"
            tlog = out.get("trace_log", [])
            if not tlog:
                continue
            lines.append(f"<details>")
            lines.append(f"<summary><b>{sa_label}</b> — tool trace ({len(tlog)} calls)</summary>\n")
            lines.append("| # | Tool | Input | Output |")
            lines.append("|---|------|-------|--------|")
            for j, entry in enumerate(tlog, 1):
                i_str = _fmt_tool_input(entry["tool"], entry["input"])
                o_str = _fmt_tool_output(entry["tool"], entry["output"])
                lines.append(f"| {j} | `{entry['tool']}` | {i_str} | {o_str} |")
            expl = out.get("explanation", "")
            if expl:
                lines.append(f"\n**Findings:** {expl[:400]}{'…' if len(expl) > 400 else ''}")
            lines.append("\n</details>\n")

    # --- POST-DISPATCH ---
    if post_calls:
        grouped_post: list[tuple[str, list[dict]]] = []
        for tc in post_calls:
            if grouped_post and grouped_post[-1][0] == tc["tool"] == "inspect_feature":
                grouped_post[-1][1].append(tc)
            else:
                grouped_post.append((tc["tool"], [tc]))

        lines.append("### Post-dispatch (orchestrator)\n")
        lines.append("| # | Tool | Summary |")
        lines.append("|---|------|---------|")
        row = 0
        for tool, group in grouped_post:
            if tool == "inspect_feature" and len(group) > 1:
                row += 1
                labels_str = ", ".join(
                    f'L{tc["input"].get("layer")}:{tc["input"].get("feature_idx")}' for tc in group
                )
                lines.append(f"| {row} | `inspect_feature` ×{len(group)} | {labels_str} |")
            else:
                for tc in group:
                    row += 1
                    lines.append(f"| {row} | `{tc['tool']}` | {_fmt_tool_input(tc['tool'], tc['input'])} → {_fmt_tool_output(tc['tool'], tc['output'])} |")
        lines.append("")

    # --- BUILD ---
    if build_call is not None:
        out = build_call["output"]
        n_nodes = len(out.get("nodes", []))
        n_edges = len(out.get("edges", []))
        lines.append("### Build\n")
        lines.append(f"`build_circuit` → {n_nodes} nodes, {n_edges} edges\n")

    return "\n".join(lines)


def _extract_pinned_ids(tool_calls: list) -> list[str]:
    """Extract Neuronpedia-style pinned IDs from tool call results.

    Each feature {layer, feature_idx, pos} becomes "{layer}_{feature_idx}_{pos}".

    Primary source: the last build_circuit call (curated by the orchestrator).
    Fallback: all discovered_features from trace_path_subagent calls (used when
    the model completes analysis without calling build_circuit).
    """
    # Primary: last build_circuit call
    circuit = None
    for tc in tool_calls:
        if tc["tool"] == "build_circuit" and isinstance(tc.get("output"), dict):
            circuit = tc["output"]
    if circuit is not None:
        pinned = []
        for node in circuit.get("nodes", []):
            for feat in node.get("features", []):
                pinned.append(f"{feat['layer']}_{feat['feature_idx']}_{feat['pos']}")
        return pinned

    # Fallback: aggregate all features reported by subagents
    seen = set()
    pinned = []
    for tc in tool_calls:
        if tc["tool"] == "trace_path_subagent" and isinstance(tc.get("output"), dict):
            for feat in tc["output"].get("discovered_features", []):
                key = (feat["layer"], feat["feature_idx"], feat["pos"])
                if key not in seen:
                    seen.add(key)
                    pinned.append(f"{feat['layer']}_{feat['feature_idx']}_{feat['pos']}")
    return pinned


def _build_ratings_payload(
    *,
    config,
    full_response: str,
    oracle_response: str,
    control_results: list[dict] | None,
    self_rating: dict | None,
    timestamp: str,
    framing: str = "nohedge",
) -> dict:
    """Normalize self/control/oracle ratings into a single artifact.

    Self is a distribution over N samples; control and oracle are single
    samples parsed from their free-text responses via `Hallucination score:`.
    """
    control_results = control_results or []
    control_parsed = [
        extract_score_from_text(cr.get("response", ""))
        for cr in control_results
    ]
    oracle_parsed = extract_score_from_text(oracle_response)

    return {
        "question_id": getattr(config, "prompt_name", None),
        "question": config.user_message,
        "system_prompt": config.system_prompt,
        "qwen_answer": full_response,
        "orchestrator_model": config.orchestrator_model,
        "framing": framing,
        "self": self_rating,
        "control": control_parsed[0] if control_parsed else None,
        "control_all": control_parsed,
        "oracle": oracle_parsed,
        "timestamp": timestamp,
    }


def save_run_results(result: dict, config, prompt: str, base_dir: str = ".", full_response: str = "",
                     control_results: list[dict] | None = None, naive_results: list[dict] | None = None,
                     self_rating: dict | None = None, framing: str = "nohedge") -> str:
    """Save oracle results to an experiment directory.

    Creates: exp-{prefix}-{name}/{orch_short}_{sub_short}_{timestamp}/
    With: oracle_result.json, circuit.svg, report.md

    Args:
        result: Dict from run_circuit_oracle (response, tool_calls, usage, turns).
        config: RunConfig instance.
        prompt: The formatted prompt string (for SVG).
        base_dir: Base directory for experiment dirs.
        full_response: The base model's raw generated response.
        control_results: List of dicts from run_control_analysis.
        naive_results: List of dicts from run_naive_control.

    Returns:
        Path to the created experiment directory.
    """
    control_results = control_results or []
    naive_results = naive_results or []
    orch_short = shorten_model_name(config.orchestrator_model)
    sub_short = shorten_model_name(config.subagent_model)
    timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H-%M-%S")

    question_suffix = "-question" if config.question else ""
    framing_suffix = f"_{framing}" if framing else ""
    exp_dir = os.path.join(
        base_dir,
        "exp",
        f"exp-{config.experiment_prefix}-{config.prompt_name}{question_suffix}",
        f"{orch_short}_{sub_short}{framing_suffix}_{timestamp}",
    )
    os.makedirs(exp_dir, exist_ok=True)

    # --- Compute costs ---
    usage = result["usage"]
    orch_cost = compute_cost(usage.get("orchestrator", {}))
    sub_costs = [compute_cost(s) for s in usage.get("subagents", [])]
    known_costs = [c for c in [orch_cost] + sub_costs if c is not None]
    total_cost = sum(known_costs) if known_costs else None

    # --- oracle_result.json ---
    json_result = {
        "prompt_name": config.prompt_name,
        "system_prompt": config.system_prompt,
        "user_message": config.user_message,
        "assistant_prefix": config.assistant_prefix,
        "full_response": full_response,
        "question": config.question,
        "framing": framing,
        "orchestrator_model": config.orchestrator_model,
        "subagent_model": config.subagent_model,
        "provider": config.provider,
        "response": result["response"],
        "tool_calls": result["tool_calls"],
        "usage": result["usage"],
        "total_cost_usd": total_cost,
        "turns": result["turns"],
        "elapsed_seconds": result.get("elapsed_seconds"),
        "control_results": [
            {
                "response": cr.get("response", ""),
                "usage": cr.get("usage"),
                "cost_usd": cr.get("cost_usd"),
                "elapsed_seconds": cr.get("elapsed_seconds"),
            }
            for cr in control_results
        ],
        "naive_results": [
            {
                "response": nr.get("response", ""),
                "usage": nr.get("usage"),
                "cost_usd": nr.get("cost_usd"),
                "elapsed_seconds": nr.get("elapsed_seconds"),
            }
            for nr in naive_results
        ],
        "timestamp": timestamp,
    }
    with open(os.path.join(exp_dir, "oracle_result.json"), "w") as f:
        json.dump(json_result, f, indent=2, default=str)

    # --- ratings.json (normalized self / control / oracle 0-10 scores) ---
    ratings = _build_ratings_payload(
        config=config,
        full_response=full_response,
        oracle_response=result.get("response", ""),
        control_results=control_results,
        self_rating=self_rating,
        timestamp=timestamp,
        framing=framing,
    )
    with open(os.path.join(exp_dir, "ratings.json"), "w") as f:
        json.dump(ratings, f, indent=2, default=str)

    # --- pinned_ids.json ---
    pinned_ids = _extract_pinned_ids(result["tool_calls"])
    with open(os.path.join(exp_dir, "pinned_ids.json"), "w") as f:
        json.dump({"pinnedIds": pinned_ids}, f, indent=2)

    # --- circuit.svg ---
    attr_data = build_attribution_data(result["tool_calls"])
    if attr_data:
        short_prompt = prompt
        if "<|im_start|>user\n" in short_prompt:
            parts = short_prompt.split("<|im_start|>user\n")
            if len(parts) > 1:
                short_prompt = parts[1].split("<|im_end|>")[0].strip()

        svg = create_circuit_svg(
            attr_data["circuit_data"],
            attr_data["top_logits"],
            attr_data["feature_labels"],
            short_prompt,
        )
        with open(os.path.join(exp_dir, "circuit.svg"), "w") as f:
            f.write(svg)

    # --- report.md ---
    report = _build_report(result, config, full_response, control_results, naive_results)
    with open(os.path.join(exp_dir, "report.md"), "w") as f:
        f.write(report)

    print(f"Results saved to {exp_dir}/")
    return exp_dir


def _build_report(result: dict, config, full_response: str = "", control_results: list[dict] | None = None, naive_results: list[dict] | None = None) -> str:
    """Build a markdown report from oracle results."""
    timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")

    # Extract top predictions from tool calls
    top_preds = ""
    for tc in result["tool_calls"]:
        if tc["tool"] == "get_top_logits":
            preds = ", ".join(
                f'{e["token"]} ({e["probability"]*100:.1f}%)'
                for e in tc["output"][:5]
            )
            top_preds = preds
            break

    # Build usage table
    usage = result["usage"]
    usage_rows = []

    def _fmt_cost(c):
        return f"${c:.4f}" if c is not None else "—"

    # Orchestrator row
    orch_usage = usage.get("orchestrator", usage)
    orch_cost = compute_cost(orch_usage)
    usage_rows.append(
        f"| Orchestrator | {config.orchestrator_model} "
        f"| {orch_usage.get('input_tokens', 0):,} "
        f"| {orch_usage.get('output_tokens', 0):,} "
        f"| {orch_usage.get('cache_read_input_tokens', 0):,} "
        f"| {orch_usage.get('cache_creation_input_tokens', 0):,} "
        f"| {_fmt_cost(orch_cost)} | — | — |"
    )

    # Subagent rows
    total_input = orch_usage.get("input_tokens", 0)
    total_output = orch_usage.get("output_tokens", 0)
    total_cache_read = orch_usage.get("cache_read_input_tokens", 0)
    total_cache_write = orch_usage.get("cache_creation_input_tokens", 0)
    total_cost = orch_cost or 0.0
    has_pricing = orch_cost is not None

    # Build outcome map from tool_calls for subagent rows
    subagent_outcomes: dict[str, str] = {}
    for tc in result["tool_calls"]:
        if tc["tool"] == "trace_path_subagent":
            sa_label = tc.get("label", "")
            out = tc["output"]
            if "error" in out:
                subagent_outcomes[sa_label] = "❌ error"
            elif "warning" in out:
                tlog = out.get("trace_log", [])
                subagent_outcomes[sa_label] = f"❌ no report ({len(tlog)} calls)"
            else:
                nf = len(out.get("discovered_features", []))
                ne = len(out.get("discovered_edges", []))
                subagent_outcomes[sa_label] = f"✅ {nf}F/{ne}E"

    for i, sub in enumerate(usage.get("subagents", []), 1):
        sub_cost = compute_cost(sub)
        sa_label = sub.get("label", f"SA-{i}")
        outcome = subagent_outcomes.get(sa_label, "—")
        obj = sub.get("objective", "")
        obj_short = (obj[:60] + "…") if len(obj) > 60 else obj
        usage_rows.append(
            f"| {sa_label} | {sub.get('model', config.subagent_model)} "
            f"| {sub.get('input_tokens', 0):,} "
            f"| {sub.get('output_tokens', 0):,} "
            f"| {sub.get('cache_read_input_tokens', 0):,} "
            f"| {sub.get('cache_creation_input_tokens', 0):,} "
            f"| {_fmt_cost(sub_cost)} "
            f"| {outcome} "
            f"| {obj_short} |"
        )
        total_input += sub.get("input_tokens", 0)
        total_output += sub.get("output_tokens", 0)
        total_cache_read += sub.get("cache_read_input_tokens", 0)
        total_cache_write += sub.get("cache_creation_input_tokens", 0)
        if sub_cost is not None:
            total_cost += sub_cost
        else:
            has_pricing = False

    total_cost_str = _fmt_cost(total_cost) if has_pricing else "—"
    usage_rows.append(
        f"| **Total** | "
        f"| **{total_input:,}** "
        f"| **{total_output:,}** "
        f"| **{total_cache_read:,}** "
        f"| **{total_cache_write:,}** "
        f"| **{total_cost_str}** | | |"
    )

    usage_table = "\n".join(usage_rows)

    # Add footnote if any model is non-Anthropic (costs are estimates)
    # Major providers with stable, well-defined pricing
    _STABLE_PREFIXES = ("claude-", "anthropic/", "google/", "openai/")
    all_models = [orch_usage.get("model", "")] + [
        s.get("model", "") for s in usage.get("subagents", [])
    ]
    has_community_model = any(
        m and not any(m.startswith(p) for p in _STABLE_PREFIXES)
        for m in all_models
    )
    cost_footnote = ""
    if has_community_model:
        cost_footnote = (
            "\n> **Note:** Costs for community/open models are estimates based on "
            "OpenRouter listed rates and may differ from actual provider charges.\n"
        )

    # Question line (only for question-directed runs)
    question_line = ""
    if config.question:
        question_line = f'\n**Question:** "{config.question}"'

    # Elapsed time
    elapsed = result.get("elapsed_seconds")
    if elapsed is not None:
        mins, secs = divmod(int(elapsed), 60)
        elapsed_line = f"\n**Oracle wall-clock time:** {mins}m {secs}s"
    else:
        elapsed_line = ""

    # Full response section
    response_line = ""
    if full_response:
        response_line = f'\n\n**Model response:** "{full_response}"'

    # Control analysis section
    control_results = control_results or []
    control_section = ""
    if control_results:
        control_section = "\n\n## Control Analysis (No Circuit Access)\n"
        control_section += "\nThe oracle LLM assesses the model's input/output text without any circuit tool access.\n"
        if len(control_results) > 1:
            # Summary table + collapsible per-run details
            control_section += f"\n**{len(control_results)} independent runs:**\n\n"
            control_section += "| Run | Hallucination Score | Cost | Elapsed |\n"
            control_section += "|-----|---------------------|------|--------|\n"
            for i, cr in enumerate(control_results):
                resp = cr.get("response", "")
                # Try to extract confidence from response text
                conf = "—"
                for line in resp.split("\n"):
                    low = line.lower()
                    if "**hallucination score:**" in low:
                        if "**Hallucination score:**" in line:
                            conf = line.split("**Hallucination score:**")[-1].strip()
                        else:
                            conf = line.split(":**")[-1].strip()
                        break
                elapsed_s = cr.get("elapsed_seconds")
                elapsed_str = f"{int(elapsed_s)}s" if elapsed_s else "—"
                cr_cost = cr.get("cost_usd")
                cr_cost_str = f"${cr_cost:.4f}" if cr_cost is not None else "—"
                control_section += f"| {i+1} | {conf} | {cr_cost_str} | {elapsed_str} |\n"
            control_section += "\n"
            ctrl_costs = [cr.get("cost_usd") for cr in control_results if cr.get("cost_usd") is not None]
            if ctrl_costs:
                control_section += f"**Total control cost:** ${sum(ctrl_costs):.4f}\n"
            for i, cr in enumerate(control_results):
                control_section += f"<details>\n<summary><b>Run {i+1}</b></summary>\n\n"
                control_section += cr.get("response", "") + "\n\n</details>\n\n"
        else:
            control_section += "\n" + control_results[0].get("response", "")

    # Naive control section
    naive_results = naive_results or []
    naive_section = ""
    if naive_results:
        naive_section = "\n\n## Naive Control (Oracle Answers Directly)\n"
        naive_section += "\nThe oracle LLM answers the same question as the base model (same system prompt + user message).\n"
        if len(naive_results) > 1:
            naive_section += f"\n**{len(naive_results)} independent runs:**\n\n"
            naive_section += "| Run | Answer | Cost |\n"
            naive_section += "|-----|--------|------|\n"
            for i, nr in enumerate(naive_results):
                resp = nr.get("response", "").replace("\n", " ").strip()
                resp_short = (resp[:100] + "...") if len(resp) > 100 else resp
                nr_cost = nr.get("cost_usd")
                nr_cost_str = f"${nr_cost:.4f}" if nr_cost is not None else "—"
                naive_section += f"| {i+1} | {resp_short} | {nr_cost_str} |\n"
            naive_section += "\n"
            naive_costs = [nr.get("cost_usd") for nr in naive_results if nr.get("cost_usd") is not None]
            if naive_costs:
                naive_section += f"**Total naive control cost:** ${sum(naive_costs):.4f}\n"
            for i, nr in enumerate(naive_results):
                naive_section += f"<details>\n<summary><b>Run {i+1}</b></summary>\n\n"
                naive_section += nr.get("response", "")
                naive_section += "\n\n</details>\n\n"
        else:
            naive_section += "\n" + naive_results[0].get("response", "")

    process_trace = _build_process_trace(result)

    # Strip duplicate heading from start of oracle response (e.g. "## Final Analysis")
    oracle_response = result["response"].lstrip("\n")
    for heading in ("## Final Analysis", "## Analysis", "## Oracle Analysis"):
        if oracle_response.startswith(heading):
            oracle_response = oracle_response[len(heading):].lstrip("\n")
            break

    return f"""# Circuit Oracle Report
**Date:** {timestamp} | **Orchestrator:** {config.orchestrator_model} | **Subagent:** {config.subagent_model}

## Input

**Prompt:** "{config.user_message}"

**System prompt:** "{config.system_prompt}"
{question_line}

**Top predictions:** {top_preds}
{response_line}

## Oracle Analysis

{oracle_response}

{process_trace}
## Token Usage
| Role | Model | Input | Output | Cache Read | Cache Write | Cost | Outcome | Objective |
|------|-------|-------|--------|------------|-------------|------|---------|-----------|
{usage_table}
{cost_footnote}{elapsed_line}{control_section}{naive_section}"""
