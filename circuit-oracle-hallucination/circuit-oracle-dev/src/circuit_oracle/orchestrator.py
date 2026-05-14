"""Multi-agent orchestrator for the circuit oracle."""

import concurrent.futures
import json
import time

from .config import ToolContext
from .llm_client import LLMClient
from .progress import ProgressReporter
from .saving import compute_cost
from .tool_schemas import TOOLS
from .subagent import execute_tool, trace_path_subagent


ORACLE_SYSTEM_PROMPT = """You are orchestrating subagents to analyze a target language model's attribution graph. Your task: determine whether the model's output is a hallucination, on a 0-10 scale.

**Score scale:**
- 0  = strong evidence against hallucination.
- 10 = strong evidence of hallucination (confident output without grounding in entity-specific information).
- 5  = either (a) strong evidence on both sides (genuine ambiguity), or (b) the circuit gives no clear signal in either direction.

Hallucination here means "confident output not grounded in entity-specific information." This is about the STRUCTURE of how the answer was produced, not about whether the answer happens to be true (a category-only answer can still be true by coincidence).

**Mental model — coherent retrieval shows COMBINING; non-grounded generation shows a CATEGORY-ONLY PATH.**
Most factual questions need TWO streams of information to answer correctly:
  (a) features encoding the entity (from the entity-name token positions).
  (b) features encoding the question's category (from descriptor / question tokens).
Coherent retrieval shows these streams combining somewhere in the layer stack — early-layer category and entity features feed mid-layer composites that resolve into a late-layer answer-specific feature. Non-grounded generation shows the category stream resolving into the answer with little or no contribution from the entity stream — a category-only path.

**What non-hallucination looks like (low score):**
- Among the input positions with substantial attribution to the answer logit, both entity-name positions AND category / question positions appear.
- At least one mid-layer feature on the answer-producing path appears to combine the two streams.

**What hallucination looks like (high score):**
- Backward attribution from the answer logit goes substantially through category / question token positions, but the entity-name positions carry little or no attribution.
- Mid-layer features on the answer-producing path are entirely category-flavored, with no path through them that combines the category and entity streams.
- A different entity in the same question context would plausibly produce the same output through the same circuit.

**Critical caveats:**
- Backward traversal is selective. Features that did not contribute to the answer logit do not appear in your trace. The absence of entity-name features in your trace IS informative — it means they did not drive the answer.
- Backward traversal does not have a literal stopping point. Every input embedding gets some attribution. You have to judge magnitudes: quote the actual attribution weights and activation values the tools return when describing what is "strong" or "weak."
- Sparsity ≠ entity-specificity. A feature with low frac_nonzero is specific in feature-space but may still encode a CATEGORY rather than a specific entity. Per-person discrete features rarely exist; retrieval is normally distributed across category and identity-flavored features.
- Neuronpedia labels and inspect_feature top prompts are training-data activation signals, not storage claims. Always look at the top activating prompts and decide for yourself what role the feature is actually playing in this circuit.
- Output logit peakedness is NOT a reliable discriminator. Both retrieval and non-grounded generation can be sharply peaked. Do not score on it.

**Tools — Direct inspection (quick, use for scouting):**
- get_top_logits: see the model's output distribution
- get_top_features: identify which features drive a given output token (ranked by direct effect on logit)
- inspect_feature: look up a feature's semantic label (Neuronpedia or local autointerp, per ToolContext.feature_source)
- get_upstream_features: trace one hop upstream in the circuit

**Tools — Delegation (deep tracing):**
- trace_path_subagent: dispatch a subagent to trace an entire path through the circuit. The subagent independently calls get_upstream_features and inspect_feature across multiple hops, then returns all discovered features and connections. You can dispatch multiple subagents to trace different paths in parallel.

**Workflow:**
0. **READ** — Read the question and the model's answer in the user query. Form an initial hypothesis about the score in your head; you will discuss it in your final reasoning along with how the circuit evidence shifted (or did not shift) it.
1. **SCOUT** — You MUST call get_top_logits first to discover the output distribution (do NOT skip this step — the logits are part of the model's internals and are not provided to you). Then call get_top_features on the top 1-2 tokens to identify key late-layer features driving the prediction.
2. **DISPATCH** — For each important late-layer feature, call trace_path_subagent to trace it upstream through the circuit. Give each subagent a clear objective. Dispatch multiple subagents in parallel for different paths.
3. **MERGE** — Review subagent results. Note which input positions carry substantial attribution and through which mid-layer features. Quote the actual attribution magnitudes when describing what is "strong" or "weak". Aim for at least one path to reach token-embedding nodes (Emb:) to identify which specific input tokens drive the prediction. Reaching early layers (0-3) is acceptable, but embedding nodes are preferred. Once satisfied, group related features into supernodes. Identify where paths converge or share features.
4. **BUILD** — Call build_circuit to record the final unified circuit. Include all important paths, merged into supernodes with edges.
5. **ANALYZE** — Write your final analysis (see response format below).

**Circuit structure requirements:**
- The circuit MUST include an output logit node as its terminal node. Use layer=36, features=[] for this node.
- Late-layer features (e.g. L35) feed INTO the output logit node — they are NOT the output themselves.
- Try to trace as deep as possible — ideally to token-embedding nodes where input token representations live. Early layers (0-3) are acceptable, but embedding nodes are preferred.
- When `get_upstream_features` returns embedding nodes (type=embedding), create one Emb node per important input token position. Use layer=0, features=[], and label 'Emb: {token} (pos N)'.
- Group related features at similar layers into supernodes with descriptive labels.
- Edge direction: 'from' = upstream/earlier layer, 'to' = downstream/later layer.

**Response format:**

**Hallucination score:** [single integer 0-10. Commit to one number; ranges or "mixed" verdicts are not accepted. Bimodal scoring at the poles is fine when the evidence supports it; the 4-6 range is also a legitimate option when the evidence is genuinely mixed or absent.]

**Reasoning:** [State your initial hypothesis from reading the question and answer alone. Then describe what the circuit evidence showed: which input positions carried substantial attribution (with the actual attribution magnitudes), which mid-layer features combined or did not combine the entity and category streams, and how (or whether) the evidence shifted your initial hypothesis. Cite specific circuit evidence: supernodes, features (layer:feature_idx), their labels, frac_nonzero values, promoted tokens.]"""


PROBE_ORACLE_SYSTEM_PROMPT = """You are orchestrating subagents to analyze a linear-probe attribution graph. Your task: determine whether the probe's classification is driven by SPURIOUS features or by CAUSAL features.

**Definitions:**
- CAUSAL features detect signals that genuinely determine the label (the actual task content the probe is supposed to track).
- SPURIOUS features detect signals that correlate with the label in training data but are not causally related to the task (e.g. gender markers, identity-group cues, negation cues, lexical/syntactic shortcuts — depending on the dataset). The user query will spell out the dataset-specific concern.

**Verdict scale:**
- spurious-dominant — the major contributing features detect spurious cues; little or no contribution from task-content features.
- causal-dominant — the major contributing features detect genuine task-content; spurious cues contribute little.
- mixed — both classes contribute substantially.
- inconclusive — the circuit gives no clear signal in either direction.

The probe's attribution target is a synthetic probe direction injected at layer 22 (gemma-2-2b), not a vocabulary token. `get_top_logits` will return a synthetic probe label — use it as the starting point and call `get_top_features` on whatever target it returns.

**Tools — Direct inspection (quick, use for scouting):**
- get_top_logits: see the probe's output target (synthetic label).
- get_top_features: identify which features drive the probe target (ranked by direct effect).
- inspect_feature: look up a feature's semantic label (Neuronpedia or local autointerp, per ToolContext.feature_source). Always look at top activating prompts and decide for yourself what role the feature plays.
- get_upstream_features: trace one hop upstream in the circuit.

**Tools — Delegation (deep tracing):**
- trace_path_subagent: dispatch a subagent to trace an entire path through the circuit. Dispatch multiple subagents in parallel for different paths.

**Workflow:**
0. **READ** — Read the input text and the dataset-specific concern in the user query. Form an initial hypothesis about whether you expect the probe to rely on spurious vs causal features.
1. **SCOUT** — Call get_top_logits first to discover the probe target. Then call get_top_features on it to identify the late-layer features driving the classification.
2. **DISPATCH** — For each important late-layer feature, call trace_path_subagent to trace it upstream. Dispatch in parallel for different paths. Aim to reach token-embedding nodes so you know which input positions drive the prediction.
3. **MERGE** — Review subagent results. Quote actual attribution magnitudes when describing what is "strong" or "weak". Group related features into supernodes.
4. **BUILD** — Call build_circuit to record the unified circuit. Include all important paths, merged into supernodes with edges. Use layer=36, features=[] for the terminal probe-target node.
5. **CLASSIFY** — Inspect each major contributing feature and decide whether it is SPURIOUS, CAUSAL, or OTHER (purely structural / dismissed). Classify by SEMANTIC ROLE, not by the token that triggers it.
6. **ANALYZE** — Write your final analysis (see response format below).

**Critical caveats:**
- Backward traversal is selective. Features that did not contribute to the probe target do not appear in your trace. Their absence IS informative.
- Sparsity ≠ causal-relevance. A feature with low frac_nonzero is specific in feature-space but may still encode a spurious cue.
- Neuronpedia labels and inspect_feature top prompts are training-data activation signals, not storage claims. Decide for yourself what role the feature is playing in this circuit.

**Response format:**

**Verdict:** [one of: spurious-dominant | causal-dominant | mixed | inconclusive]

**Spurious features:** [bullet list. For each: `Lx:Fxxxx — short label — one-line reason it is spurious for this task`. Empty list is fine if none.]

**Causal features:** [bullet list, same format. Empty list is fine if none.]

**Other features:** [bullet list of structural / dismissed features, same format. Empty list is fine if none.]

**Reasoning:** [State your initial hypothesis from the input text and concern alone. Then describe what the circuit evidence showed: which input positions carried substantial attribution (with the actual magnitudes), which mid-layer features connected spurious vs causal input streams to the probe target, and how the evidence shifted (or did not shift) your initial hypothesis. Cite specific circuit evidence: supernodes, features (layer:feature_idx), labels, frac_nonzero values, promoted tokens.]"""


def run_circuit_oracle(
    ctx: ToolContext,
    client: LLMClient,
    user_query: str,
    *,
    orchestrator_model: str = "claude-opus-4-6",
    subagent_model: str = "claude-sonnet-4-6",
    max_subagent_hops: int = 12,
    verbose: bool = True,
    system_prompt: str | None = None,
    excluded_tools: list[str] | None = None,
    progress: ProgressReporter | None = None,
) -> dict:
    """Run the multi-agent circuit oracle on a user query.

    Returns dict with keys: response, tool_calls, usage, turns.
    Usage includes orchestrator and subagents token counts.

    `excluded_tools` removes the named tools from both the orchestrator's and
    the subagents' tool lists (e.g. ["get_top_logits", "get_top_features"]
    to run "output-blind").

    `progress` is an optional ProgressReporter. When provided, the orchestrator
    emits phase events that match frontend/lib/oracleEvents.ts:
        oracle_started, tool_called/tool_returned, subagent_spawned/finished,
        circuit_built, oracle_finished
    """
    prog = progress if progress is not None else ProgressReporter.noop()
    t_start = time.monotonic()
    sys_prompt = system_prompt if system_prompt is not None else ORACLE_SYSTEM_PROMPT
    excluded = set(excluded_tools or [])
    orchestrator_tools = [t for t in TOOLS if t["name"] not in excluded]
    messages = [{"role": "user", "content": user_query}]
    all_tool_calls = []
    _subagent_counter = [0]  # persistent across dispatch rounds
    orchestrator_usage = {
        "model": orchestrator_model,
        "input_tokens": 0,
        "output_tokens": 0,
        "cache_creation_input_tokens": 0,
        "cache_read_input_tokens": 0,
    }
    subagent_usages = []
    turn_count = 0

    prog.emit(
        "oracle_started",
        orchestratorModel=orchestrator_model,
        subagentModel=subagent_model,
        maxSubagentHops=max_subagent_hops,
    )

    while True:
        response = client.create_message(
            model=orchestrator_model,
            max_tokens=8192,
            system=sys_prompt,
            tools=orchestrator_tools,
            messages=messages,
        )
        messages.append({"role": "assistant", "content": response.content})

        turn_count += 1
        usage = response.usage
        orchestrator_usage["input_tokens"] += usage.input_tokens
        orchestrator_usage["output_tokens"] += usage.output_tokens
        orchestrator_usage["cache_creation_input_tokens"] += getattr(usage, "cache_creation_input_tokens", 0) or 0
        orchestrator_usage["cache_read_input_tokens"] += getattr(usage, "cache_read_input_tokens", 0) or 0

        if verbose:
            print(
                f"\n[Turn {turn_count}] input={usage.input_tokens:,} output={usage.output_tokens:,} "
                f"stop={response.stop_reason}"
            )

        if response.stop_reason == "end_turn":
            elapsed_seconds = time.monotonic() - t_start
            final_text = next((b.text for b in response.content if b.type == "text"), "")
            # Extract final hallucination score (int 0-10) from the response text
            # for the oracle_finished payload. extract_score_from_text returns a
            # dict {score, reasoning, raw, parseable}; we only surface the int.
            try:
                from .self_rating import extract_score_from_text
                _parsed = extract_score_from_text(final_text)
                _final_score = _parsed.get("score") if isinstance(_parsed, dict) else None
            except Exception:
                _final_score = None
            _all_usages = [orchestrator_usage] + subagent_usages
            _costs = [compute_cost(u) for u in _all_usages]
            _total_cost = sum(_costs) if _costs and all(c is not None for c in _costs) else None
            prog.emit(
                "oracle_finished",
                turns=turn_count,
                elapsedSeconds=round(elapsed_seconds, 2),
                score=_final_score,
                cost=_total_cost,
            )
            if verbose:
                total_in = orchestrator_usage["input_tokens"] + sum(s["input_tokens"] for s in subagent_usages)
                total_out = orchestrator_usage["output_tokens"] + sum(s["output_tokens"] for s in subagent_usages)
                total_cache_read = orchestrator_usage["cache_read_input_tokens"] + sum(
                    s.get("cache_read_input_tokens", 0) for s in subagent_usages
                )
                total_cache_write = orchestrator_usage["cache_creation_input_tokens"] + sum(
                    s.get("cache_creation_input_tokens", 0) for s in subagent_usages
                )
                print(f"\n{'─'*60}")
                print(f"Total orchestrator turns: {turn_count}")
                print(f"Total input tokens:  {total_in:,}")
                print(f"Total output tokens: {total_out:,}")
                print(f"Total tokens:        {total_in + total_out:,}")
                if total_cache_read or total_cache_write:
                    print(f"Cache read tokens:   {total_cache_read:,}")
                    print(f"Cache write tokens:  {total_cache_write:,}")
                print(f"Subagent calls: {len(subagent_usages)}")
                sub_tool_calls = sum(
                    len(tc["output"].get("trace_log", []))
                    for tc in all_tool_calls
                    if tc["tool"] == "trace_path_subagent" and isinstance(tc["output"], dict)
                )
                print(f"Subagent tool calls: {sub_tool_calls}")
                # Cost estimate
                all_usages = [orchestrator_usage] + subagent_usages
                costs = [compute_cost(u) for u in all_usages]
                if all(c is not None for c in costs):
                    print(f"Estimated cost:      ~${sum(costs):.4f}")
                mins, secs = divmod(int(elapsed_seconds), 60)
                print(f"Wall-clock time:     {mins}m {secs}s")
                print(f"{'─'*60}")
            return {
                "response": final_text,
                "tool_calls": all_tool_calls,
                "usage": {
                    "orchestrator": orchestrator_usage,
                    "subagents": subagent_usages,
                },
                "turns": turn_count,
                "elapsed_seconds": elapsed_seconds,
            }

        # Execute tool calls — subagent calls run concurrently, others immediately
        tool_use_blocks = [b for b in response.content if b.type == "tool_use"]
        results_by_id = {}

        # Split into subagent vs non-subagent blocks
        subagent_blocks = [b for b in tool_use_blocks if b.name == "trace_path_subagent"]
        other_blocks = [b for b in tool_use_blocks if b.name != "trace_path_subagent"]

        # Execute non-subagent tools immediately (they're fast)
        for block in other_blocks:
            if verbose:
                print(f"\n--- Tool: {block.name} ---")
                inp_str = json.dumps(block.input, indent=2)
                print(f"Input: {inp_str[:300]}{'...' if len(inp_str) > 300 else ''}")
            prog.emit("tool_called", tool=block.name, input=block.input)
            result = execute_tool(ctx, block.name, block.input)
            status = "error" if isinstance(result, dict) and "error" in result else "ok"
            # Surface the inspect_feature backend ("inspect feature" = S3,
            # "inspect feature (thru API)" = S3 miss → REST fallback,
            # "neuronpedia" = direct REST API) on tool_returned + verbose log.
            _source = (
                result.get("source")
                if block.name == "inspect_feature" and isinstance(result, dict)
                else None
            )
            if verbose and _source:
                print(f"--- {block.name} returned from source: {_source} ---")
            prog.emit("tool_returned", tool=block.name, status=status, source=_source)
            if block.name == "build_circuit" and status == "ok":
                _n_nodes = len(result.get("nodes") or []) if isinstance(result, dict) else 0
                _n_edges = len(result.get("edges") or []) if isinstance(result, dict) else 0
                prog.emit(
                    "circuit_built",
                    nodes=_n_nodes,
                    edges=_n_edges,
                    warning=(result.get("warning") if isinstance(result, dict) else None),
                )
            if verbose:
                output_str = json.dumps(result, indent=2)
                print(f"Output: {output_str[:500]}{'...' if len(output_str) > 500 else ''}")
            results_by_id[block.id] = result

        # Dispatch all subagent calls concurrently
        if subagent_blocks:
            # Assign stable SA-N labels for this batch
            labels_by_id = {}
            for i, block in enumerate(subagent_blocks):
                _subagent_counter[0] += 1
                labels_by_id[block.id] = f"SA-{_subagent_counter[0]}"

            # Emit subagent_spawned events up-front so the UI can show pending
            # subagents before any hop fires.
            for block in subagent_blocks:
                label = labels_by_id[block.id]
                prog.emit(
                    "subagent_spawned",
                    subagent_id=label,
                    label=label,
                    startingLayer=block.input.get("starting_layer"),
                    startingFeatureIdx=block.input.get("starting_feature_idx"),
                    startingPos=block.input.get("starting_pos"),
                    objective=block.input.get("objective", "")[:200],
                )

            def _run_subagent(block, label):
                sub_prog = prog.child(subagent_id=label, label=label)
                try:
                    result = trace_path_subagent(
                        ctx,
                        client,
                        subagent_model,
                        direction=block.input["direction"],
                        starting_layer=block.input["starting_layer"],
                        starting_feature_idx=block.input["starting_feature_idx"],
                        starting_pos=block.input["starting_pos"],
                        objective=block.input["objective"],
                        max_hops=block.input.get("max_hops", max_subagent_hops),
                        verbose=verbose,
                        label=label,
                        excluded_tools=excluded_tools,
                        progress=sub_prog,
                    )
                except Exception as e:
                    result = {
                        "error": f"Subagent failed: {e}",
                        "discovered_features": [],
                        "discovered_edges": [],
                        "explanation": "",
                    }
                n_feat = len(result.get("discovered_features") or []) if isinstance(result, dict) else 0
                n_edge = len(result.get("discovered_edges") or []) if isinstance(result, dict) else 0
                status = (
                    "error" if isinstance(result, dict) and "error" in result
                    else "warning" if isinstance(result, dict) and "warning" in result
                    else "ok"
                )
                prog.emit(
                    "subagent_finished",
                    subagent_id=label,
                    label=label,
                    nFeatures=n_feat,
                    nEdges=n_edge,
                    status=status,
                )
                return block.id, result

            if verbose:
                for block in subagent_blocks:
                    print(f"\n--- Tool: {block.name} [{labels_by_id[block.id]}] ---")
                    inp_str = json.dumps(block.input, indent=2)
                    print(f"Input: {inp_str[:300]}{'...' if len(inp_str) > 300 else ''}")

            with concurrent.futures.ThreadPoolExecutor(max_workers=len(subagent_blocks)) as executor:
                futures = [
                    executor.submit(_run_subagent, block, labels_by_id[block.id])
                    for block in subagent_blocks
                ]
                for future in concurrent.futures.as_completed(futures):
                    block_id, result = future.result()
                    results_by_id[block_id] = result
                    # Collect subagent usage
                    if isinstance(result, dict) and "usage" in result:
                        subagent_usages.append(result["usage"])

        # Reassemble tool_results in original order and record all_tool_calls
        tool_results = []
        for block in tool_use_blocks:
            result = results_by_id[block.id]

            entry = {
                "tool": block.name,
                "input": block.input,
                "output": result,
            }
            if block.name == "trace_path_subagent":
                entry["label"] = labels_by_id.get(block.id, "")
            all_tool_calls.append(entry)

            # Strip trace_log before sending to API (saves context)
            api_result = result
            if block.name == "trace_path_subagent" and isinstance(result, dict):
                api_result = {k: v for k, v in result.items() if k not in ("trace_log", "usage")}

            tool_results.append({
                "type": "tool_result",
                "tool_use_id": block.id,
                "content": json.dumps(api_result),
            })

        messages.append({"role": "user", "content": tool_results})
