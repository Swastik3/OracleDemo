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

from .hallucination_demo import DemoConfig, run_hallucination_demo  # noqa: E402
from .progress import ProgressReporter  # noqa: E402
from .saving import compute_cost  # noqa: E402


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
socketio = SocketIO(
    app,
    cors_allowed_origins="*",
    async_mode="eventlet",
    ping_timeout=60,
    ping_interval=25,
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
    sid = request.sid
    data = data or {}
    run_id = data.get("runId") or data.get("queryId") or f"run-{uuid.uuid4().hex[:12]}"
    prompt = data.get("prompt") or data.get("query") or ""

    if not prompt.strip():
        emit("oracle_error", {"runId": run_id, "message": "No prompt provided"})
        return

    # Keep query_processing for any legacy chat UI; the new oracle-first UI
    # drives its own running state off the first oracle_event.
    emit("query_processing", {"queryId": run_id, "runId": run_id, "status": "processing"})
    logger.info("Starting oracle run %s for sid=%s prompt=%r", run_id, sid, prompt[:80])
    socketio.start_background_task(_run_oracle, sid, run_id, prompt)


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
