"""Socket.IO client smoke test — drives the running server the same way the frontend will.

Expects the server to be listening on http://localhost:5001 already.

Usage:
    uv run python tests/test_server_smoke.py "The capital of France is"
"""

from __future__ import annotations

import os
import sys
import time

import socketio


def main(prompt: str, timeout_s: float = 300.0) -> int:
    sio = socketio.Client(logger=False)
    events_seen: list[dict] = []
    done = {"ok": False, "err": None, "result": None, "answer": None}

    @sio.event
    def connect():
        print(f"[client] connected (sid={sio.sid})")

    @sio.event
    def connected(data):
        print(f"[client] handshake: {data}")

    @sio.event
    def disconnect():
        print("[client] disconnected")

    @sio.on("query_processing")
    def _qp(data):
        print(f"[client] query_processing: {data}")

    @sio.on("oracle_event")
    def _evt(evt):
        events_seen.append(evt)
        phase = evt.get("phase")
        sa = evt.get("subagentId")
        meta = evt.get("meta") or {}
        extras = " · ".join(
            f"{k}={v}"
            for k, v in meta.items()
            if k in ("tool", "numNodes", "numLinks", "hop", "maxHops", "nFeatures",
                     "nEdges", "score", "cost", "turns", "nodes", "edges", "error")
        )
        print(f"[evt {len(events_seen):3d}] {phase}"
              + (f"  [{sa}]" if sa else "")
              + (f"  {extras}" if extras else ""))
        if phase == "oracle_finished":
            done["ok"] = True

    @sio.on("oracle_result")
    def _res(payload):
        done["result"] = payload
        print(f"[client] oracle_result: prediction={payload.get('prediction')} "
              f"score={payload.get('score')} confidence={payload.get('confidence'):.2f} "
              f"cost=${payload.get('cost')}")

    @sio.on("query_result")
    def _qr(data):
        done["answer"] = data.get("answer", "")
        print(f"[client] query_result: {len(done['answer'])} chars")

    @sio.on("query_error")
    def _qe(data):
        done["err"] = data.get("error", "?")
        print(f"[client] query_error: {done['err']}")

    @sio.on("oracle_error")
    def _oe(data):
        done["err"] = data.get("message", "?")
        print(f"[client] oracle_error: {done['err']}")

    sio.connect("http://localhost:5001", transports=["websocket"])
    run_id = f"test-{int(time.time())}"
    # Use the primary 'run_oracle' event with the frontend's exact payload shape.
    sio.emit("run_oracle", {"prompt": prompt, "runId": run_id})

    t0 = time.time()
    while time.time() - t0 < timeout_s:
        if done["ok"] or done["err"]:
            time.sleep(0.5)  # grace for final emits
            break
        sio.sleep(0.25)

    sio.disconnect()

    print()
    print("=== Summary ===")
    print(f"events: {len(events_seen)}")
    print(f"phases: {[e['phase'] for e in events_seen]}")
    if done["err"]:
        print(f"ERROR: {done['err']}")
        return 1
    if not done["ok"]:
        print("TIMEOUT: oracle_finished not seen")
        return 2
    if not done["result"]:
        print("oracle_result missing")
        return 3
    if not done["answer"]:
        print("query_result missing")
        return 4
    print("All expected events received.")
    return 0


if __name__ == "__main__":
    prompt = sys.argv[1] if len(sys.argv) > 1 else "The capital of France is"
    raise SystemExit(main(prompt))
