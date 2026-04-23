"""Thread-safe progress event emitter for the oracle run.

The oracle runs subagents in a ThreadPoolExecutor, so any callback-based
reporter must be safe under concurrent calls. The default is a no-op, so
existing call sites that don't pass a reporter see zero behavior change.

Event shape matches frontend/lib/oracleEvents.ts::OracleEvent:
    { phase, ts, runId, subagentId?, label?, meta? }

Keep the phase strings aligned with oracleEvents.ts::OraclePhase — drift
there breaks the UI.
"""

from __future__ import annotations

import threading
import time
from typing import Any, Callable


EventCallback = Callable[[dict], None]


class ProgressReporter:
    """Thread-safe emitter that forwards each event dict to a callback.

    Default (callback=None) is a silent no-op. All emit() calls are guarded by
    an internal lock so subagent threads don't interleave socketio.emit calls.
    """

    def __init__(self, callback: EventCallback | None = None, run_id: str = "") -> None:
        self._cb = callback
        self._run_id = run_id
        self._lock = threading.Lock()

    @property
    def run_id(self) -> str:
        return self._run_id

    def emit(
        self,
        phase: str,
        *,
        subagent_id: str | int | None = None,
        label: str | None = None,
        **meta: Any,
    ) -> None:
        if self._cb is None:
            return
        evt: dict[str, Any] = {
            "phase": phase,
            "ts": time.time(),
            "runId": self._run_id,
            "meta": meta,
        }
        if subagent_id is not None:
            evt["subagentId"] = subagent_id
        if label:
            evt["label"] = label
        with self._lock:
            try:
                self._cb(evt)
            except Exception:
                # Telemetry must never kill the oracle run.
                pass

    def child(self, *, subagent_id: str | int, label: str = "") -> "_BoundReporter":
        """Derive a reporter that auto-tags every emit with a subagent_id.

        Shares the same callback + lock, so events from all subagents still
        serialize through one mutex.
        """
        return _BoundReporter(self, subagent_id=subagent_id, label=label)

    @classmethod
    def noop(cls) -> "ProgressReporter":
        return cls(callback=None)


class _BoundReporter:
    """Reporter wrapper that pre-fills subagent_id/label on every emit."""

    def __init__(self, parent: ProgressReporter, *, subagent_id: str | int, label: str = "") -> None:
        self._parent = parent
        self._subagent_id = subagent_id
        self._label = label

    @property
    def run_id(self) -> str:
        return self._parent.run_id

    def emit(self, phase: str, **meta: Any) -> None:
        self._parent.emit(
            phase,
            subagent_id=self._subagent_id,
            label=self._label or None,
            **meta,
        )
