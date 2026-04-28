"""Flask-SocketIO bridge from frontend to `run_hallucination_demo`.

Receives `query` events over WebSocket, runs the oracle in a SocketIO
background task, and streams progress events back on the `oracle_event`
channel. Matches the contract defined in frontend/lib/oracleEvents.ts.

Run locally:
    uv sync --extra server
    uv run python backend/server.py         # thin launcher imports this module

Environment (read from <repo-root>/.env via python-dotenv):
    OPENROUTER_API_KEY — needed for the default gpt-5.4 / gpt-oss-120b models.
    ANTHROPIC_API_KEY  — needed only if DemoConfig(provider="anthropic") is used.
    HF_TOKEN           — needed on first-run to download the Qwen3-4B tokenizer.
"""

from __future__ import annotations

# NOTE: eventlet.monkey_patch() must be called BEFORE this module is imported
# (i.e. in the top-level launcher — see backend/server.py). If it isn't, the
# Anthropic/OpenRouter SDK's HTTP calls won't yield cooperatively and
# WebSocket clients will disconnect mid-run. We don't monkey_patch here
# because by the time this module loads, the package __init__ has already
# pulled in torch, which breaks late-patching.

import logging
import os
import time
import uuid

from dotenv import load_dotenv
from flask import Flask, jsonify, request
from flask_cors import CORS
from flask_socketio import SocketIO, emit

# Load .env from cwd (and from the package's sibling dirs); hallucination_demo
# does its own walk-up load too, so this just makes sure server-level imports
# that need keys early see them.
load_dotenv()

from .hallucination_demo import (  # noqa: E402
    DemoConfig,
    run_hallucination_demo,
    run_oracle_from_uploaded_graph,
)
from .progress import ProgressReporter  # noqa: E402
from .saving import compute_cost  # noqa: E402
from .spurious_demo import run_spurious_correlation_demo  # noqa: E402


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


# Score >= HALLUCINATION_THRESHOLD on the 0-10 rubric flips the prediction.
# 5 is "ambiguous"; we pick 6 so clearly-mixed cases default to FAITHFUL.
HALLUCINATION_THRESHOLD = 6


app = Flask(__name__)
CORS(app, resources={r"/*": {"origins": "*"}})

# Default Flask-SocketIO buffer is 1 MB. Neuronpedia attribution-graph JSON for
# the spurious-correlation flow is regularly 5–50 MB (probe circuits over a
# 16k-feature SAE), so without bumping this the upload event is silently
# dropped at the transport layer and the handler never fires. 128 MB is a
# generous ceiling — set MAX_WS_PAYLOAD_MB in the env to override.
_max_payload_mb = int(os.environ.get("MAX_WS_PAYLOAD_MB", "128"))
_MAX_HTTP_BUFFER_SIZE = _max_payload_mb * 1024 * 1024

socketio = SocketIO(
    app,
    cors_allowed_origins="*",
    async_mode="eventlet",
    ping_timeout=60,
    ping_interval=25,
    max_http_buffer_size=_MAX_HTTP_BUFFER_SIZE,
)


@app.route("/api/health", methods=["GET"])
def health_check():
    return jsonify({"status": "healthy"})


@socketio.on("connect")
def _on_connect():
    logger.info("Client connected: %s", request.sid)
    emit("connected", {"status": "connected"})


@socketio.on("disconnect")
def _on_disconnect():
    logger.info("Client disconnected: %s", request.sid)


@socketio.on("run_oracle")
def _on_run_oracle(data):
    """Primary entry point. Matches the frontend's InputForm contract:
    it sends `socketService.send('run_oracle', {runId, prompt})`."""
    return _dispatch_oracle(data)


# Backwards-compat alias: earlier client versions sent `query` with
# `{queryId, query}`. Still works.
@socketio.on("query")
def _on_query(data):
    data = data or {}
    normalized = {
        "runId": data.get("runId") or data.get("queryId"),
        "prompt": data.get("prompt") or data.get("query"),
    }
    return _dispatch_oracle(normalized)


def _dispatch_oracle(data):
    """Route a `run_oracle` event to the correct background task based on the
    new payload shape: `{runId, task, model, promptId, graph, graphFileName}`.

    Dispatch rules:
      - task == "hallucination", graph absent → run_hallucination_demo(prompt)
      - task == "hallucination", graph present → run_oracle_from_uploaded_graph
      - task == "spurious-correlation" → run_spurious_correlation_demo (graph required)
      - default task is "hallucination" so legacy `{runId, prompt}` payloads still work.
    """
    sid = request.sid
    data = data or {}
    run_id = data.get("runId") or data.get("queryId") or f"run-{uuid.uuid4().hex[:12]}"
    task = (data.get("task") or "hallucination").lower()
    prompt_id = data.get("promptId")
    graph = data.get("graph") or data.get("graphJson")
    legacy_prompt = data.get("prompt") or data.get("query") or ""

    # Visibility: log the dispatch decision unconditionally so the operator
    # can confirm an event reached the server even when the payload is
    # malformed. Avoid logging the graph itself — it can be tens of MB.
    try:
        graph_size = (
            len(graph) if isinstance(graph, str)
            else (sum(len(str(k)) for k in graph) if isinstance(graph, dict) else 0)
        )
    except Exception:
        graph_size = -1
    logger.info(
        "run_oracle dispatch: sid=%s runId=%s task=%s promptId=%s "
        "graph_present=%s graph_top_keys=%s legacy_prompt=%s",
        sid, run_id, task, prompt_id,
        bool(graph),
        list(graph.keys())[:6] if isinstance(graph, dict) else "n/a",
        bool(legacy_prompt),
    )

    if task == "hallucination":
        if graph:
            emit(
                "query_processing",
                {"queryId": run_id, "runId": run_id, "status": "processing"},
            )
            logger.info(
                "Starting hallucination upload-oracle run %s for sid=%s slug=%s",
                run_id, sid,
                (graph.get("metadata", {}) or {}).get("slug", "<unknown>")
                if isinstance(graph, dict) else "<raw-string>",
            )
            socketio.start_background_task(
                _run_oracle_uploaded, sid, run_id, graph, None,
            )
            return

        if not legacy_prompt.strip():
            emit("oracle_error", {"runId": run_id, "message": "No prompt provided"})
            return
        emit(
            "query_processing",
            {"queryId": run_id, "runId": run_id, "status": "processing"},
        )
        logger.info(
            "Starting hallucination oracle run %s for sid=%s prompt=%r",
            run_id, sid, legacy_prompt[:80],
        )
        socketio.start_background_task(_run_oracle, sid, run_id, legacy_prompt)
        return

    if task == "spurious-correlation" or task == "spurious_correlation":
        if not graph:
            emit(
                "oracle_error",
                {"runId": run_id, "message": "graph required for spurious-correlation"},
            )
            return
        if not prompt_id:
            emit(
                "oracle_error",
                {"runId": run_id, "message": "promptId required for spurious-correlation"},
            )
            return
        emit(
            "query_processing",
            {"queryId": run_id, "runId": run_id, "status": "processing"},
        )
        logger.info(
            "Starting spurious-correlation oracle run %s for sid=%s promptId=%s slug=%s",
            run_id, sid, prompt_id,
            (graph.get("metadata", {}) or {}).get("slug", "<unknown>")
            if isinstance(graph, dict) else "<raw-string>",
        )
        socketio.start_background_task(
            _run_oracle_spurious, sid, run_id, graph, prompt_id,
        )
        return

    emit("oracle_error", {"runId": run_id, "message": f"unknown task: {task}"})


@socketio.on("run_oracle_with_uploaded_graph")
def _on_run_oracle_with_uploaded_graph(data):
    """User-uploaded-graph entry point.

    Frontend payload: `{runId, graphJson, question?}`. `graphJson` is the
    full attribution-graph dict (already parsed client-side); `question` is
    an optional follow-up appended to the oracle query.
    """
    sid = request.sid
    data = data or {}
    run_id = data.get("runId") or f"run-{uuid.uuid4().hex[:12]}"
    graph_json = data.get("graphJson") or data.get("graph_json")
    question = data.get("question") or None

    if not graph_json:
        emit("oracle_error", {"runId": run_id, "message": "No graphJson provided"})
        return
    if not isinstance(graph_json, (dict, str)):
        emit(
            "oracle_error",
            {"runId": run_id, "message": "graphJson must be a JSON object or string"},
        )
        return

    emit(
        "query_processing",
        {"queryId": run_id, "runId": run_id, "status": "processing"},
    )
    logger.info(
        "Starting upload-oracle run %s for sid=%s slug=%s",
        run_id, sid,
        (graph_json.get("metadata", {}) or {}).get("slug", "<unknown>")
        if isinstance(graph_json, dict) else "<raw-string>",
    )
    socketio.start_background_task(
        _run_oracle_uploaded, sid, run_id, graph_json, question,
    )


def _run_oracle(sid: str, run_id: str, prompt: str) -> None:
    """Background task: runs the oracle and forwards progress events."""
    def push(evt: dict) -> None:
        # Called from arbitrary threads (orchestrator + subagent pool).
        # socketio.emit is thread-safe under eventlet.
        socketio.emit("oracle_event", evt, room=sid)

    reporter = ProgressReporter(callback=push, run_id=run_id)

    try:
        result = run_hallucination_demo(prompt, progress=reporter)
        payload = _to_result_payload(run_id, result)
        socketio.emit("oracle_result", payload, room=sid)
        # Legacy chat bubble — harmless for the oracle UI (no listener).
        socketio.emit(
            "query_result",
            {
                "queryId": run_id,
                "runId": run_id,
                "status": "completed",
                "answer": result.get("response", ""),
            },
            room=sid,
        )
        logger.info(
            "Oracle run %s complete: score=%s prediction=%s turns=%s",
            run_id, payload.get("score"), payload.get("prediction"),
            result.get("turns"),
        )
    except Exception as e:  # noqa: BLE001
        logger.exception("Oracle run %s failed", run_id)
        socketio.emit(
            "oracle_event",
            {
                "phase": "oracle_finished",
                "ts": time.time(),
                "runId": run_id,
                "meta": {"error": str(e)},
            },
            room=sid,
        )
        # Canonical error shape matches frontend/lib/oracleEvents.ts::OracleErrorPayload.
        socketio.emit("oracle_error", {"runId": run_id, "message": str(e)}, room=sid)
        # Legacy alias — harmless, kept for any remaining listeners.
        socketio.emit("query_error", {"queryId": run_id, "runId": run_id, "error": str(e)}, room=sid)


def _run_oracle_uploaded(sid: str, run_id: str, graph_json, question) -> None:
    """Background task: run the oracle against a user-uploaded graph.

    Mirrors `_run_oracle` exactly except for the underlying entry point.
    Emits the same `oracle_event` / `oracle_result` / `oracle_error` shapes
    so the frontend doesn't need a separate handler tree.
    """
    def push(evt: dict) -> None:
        socketio.emit("oracle_event", evt, room=sid)

    reporter = ProgressReporter(callback=push, run_id=run_id)
    try:
        result = run_oracle_from_uploaded_graph(
            graph_json, question=question, progress=reporter,
        )
        payload = _to_result_payload(run_id, result)
        socketio.emit("oracle_result", payload, room=sid)
        socketio.emit(
            "query_result",
            {
                "queryId": run_id,
                "runId": run_id,
                "status": "completed",
                "answer": result.get("response", ""),
            },
            room=sid,
        )
        logger.info(
            "Upload-oracle run %s complete: score=%s prediction=%s turns=%s",
            run_id, payload.get("score"), payload.get("prediction"),
            result.get("turns"),
        )
    except Exception as e:  # noqa: BLE001
        logger.exception("Upload-oracle run %s failed", run_id)
        socketio.emit(
            "oracle_event",
            {
                "phase": "oracle_finished",
                "ts": time.time(),
                "runId": run_id,
                "meta": {"error": str(e)},
            },
            room=sid,
        )
        socketio.emit("oracle_error", {"runId": run_id, "message": str(e)}, room=sid)
        socketio.emit(
            "query_error",
            {"queryId": run_id, "runId": run_id, "error": str(e)},
            room=sid,
        )


def _run_oracle_spurious(sid: str, run_id: str, graph_json, prompt_id: str) -> None:
    """Background task: run the oracle in spurious-correlation mode.

    Mirrors `_run_oracle_uploaded` exactly except for the underlying entry
    point. Emits the same `oracle_event` / `oracle_result` / `oracle_error`
    shapes so the frontend reuses its existing handler tree.
    """
    def push(evt: dict) -> None:
        socketio.emit("oracle_event", evt, room=sid)

    reporter = ProgressReporter(callback=push, run_id=run_id)
    try:
        result = run_spurious_correlation_demo(
            graph_json, prompt_id, progress=reporter,
        )
        payload = _to_result_payload(run_id, result)
        # Surface the dataset routing decision and task tag so the frontend
        # can render a different result-card variant if it wants to.
        payload["task"] = result.get("task", "spurious-correlation")
        payload["dataset"] = result.get("dataset")
        payload["promptId"] = result.get("promptId", prompt_id)
        # LLM judge output (spurious_fraction, dominant, named feature lists).
        # `judge` may be absent if the user passed run_judge=False or the call
        # short-circuited before judging — frontend should treat it as optional.
        if "judge" in result:
            payload["judge"] = result["judge"]
        if "spurious_fraction" in result:
            payload["spuriousFraction"] = result["spurious_fraction"]
        if "judge_dominant" in result:
            payload["judgeDominant"] = result["judge_dominant"]
        socketio.emit("oracle_result", payload, room=sid)
        socketio.emit(
            "query_result",
            {
                "queryId": run_id,
                "runId": run_id,
                "status": "completed",
                "answer": result.get("response", ""),
            },
            room=sid,
        )
        logger.info(
            "Spurious-correlation oracle run %s complete: dataset=%s turns=%s",
            run_id, result.get("dataset"), result.get("turns"),
        )
    except Exception as e:  # noqa: BLE001
        logger.exception("Spurious-correlation oracle run %s failed", run_id)
        socketio.emit(
            "oracle_event",
            {
                "phase": "oracle_finished",
                "ts": time.time(),
                "runId": run_id,
                "meta": {"error": str(e)},
            },
            room=sid,
        )
        socketio.emit("oracle_error", {"runId": run_id, "message": str(e)}, room=sid)
        socketio.emit(
            "query_error",
            {"queryId": run_id, "runId": run_id, "error": str(e)},
            room=sid,
        )


def _to_result_payload(run_id: str, result: dict) -> dict:
    """Map `run_hallucination_demo` output to the OracleResultPayload the frontend expects."""
    score = result.get("score")
    # Be defensive: if an older caller passed the full extract_score_from_text
    # dict ({score, reasoning, ...}) instead of just the int, unwrap it.
    if isinstance(score, dict):
        score = score.get("score")
    if not isinstance(score, int):
        score = None
    if score is None:
        prediction, confidence = "FAITHFUL", 0.0
    else:
        prediction = "HALLUCINATED" if score >= HALLUCINATION_THRESHOLD else "FAITHFUL"
        confidence = min(1.0, abs(score - 5) / 5.0)

    cost = None
    usage = result.get("usage") or {}
    try:
        parts = [usage.get("orchestrator", {})] + list(usage.get("subagents", []))
        costs = [compute_cost(p) for p in parts if p]
        if costs and all(c is not None for c in costs):
            cost = round(sum(costs), 4)
    except Exception:
        pass

    return {
        "runId": run_id,
        "report": result.get("response", ""),
        "prediction": prediction,
        "confidence": confidence,
        "score": score,
        "graphUrl": result.get("graph_url", ""),
        "circuitSvg": result.get("circuit_svg", ""),
        "slug": result.get("slug", ""),
        "cost": cost,
        # Extras useful to the frontend even if the typed contract doesn't require them:
        "topLogitToken": result.get("top_logit_token", ""),
        "topLogitProb": result.get("top_logit_prob", 0.0),
        "s3url": result.get("s3url", ""),
    }


def main() -> None:
    port = int(os.environ.get("PORT", "5001"))
    host = os.environ.get("HOST", "0.0.0.0")
    # Debug mode's auto-reloader spawns a child process that tears down any
    # in-flight oracle run when source files change — very confusing for the
    # frontend. Only enable it when explicitly asked via DEBUG=1.
    debug = os.environ.get("DEBUG") == "1"
    logger.info(
        "Starting circuit-oracle server on %s:%s (debug=%s)", host, port, debug
    )
    socketio.run(app, host=host, port=port, debug=debug, use_reloader=debug)


if __name__ == "__main__":
    main()
