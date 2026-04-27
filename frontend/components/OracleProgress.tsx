import React, { useEffect, useMemo, useRef, useState } from 'react';
import { ChevronDown, ChevronRight, Loader2 } from 'lucide-react';
import {
  OracleEvent,
  formatOracleEvent,
  formatTimestamp,
  getTimezoneLabel,
  phaseIcon,
} from '@/lib/oracleEvents';

interface OracleProgressProps {
  events: OracleEvent[];
  status: 'running' | 'done' | 'error';
  error?: string;
  startedAt?: number;
}

const MAX_VISIBLE_EVENTS = 200;
const DEFAULT_LOG_HEIGHT = 256;
const MIN_LOG_HEIGHT = 96;
const MAX_LOG_HEIGHT = 1200;

const OracleProgress: React.FC<OracleProgressProps> = ({
  events,
  status,
  error,
  startedAt,
}) => {
  const [expanded, setExpanded] = useState<boolean>(true);
  const [elapsed, setElapsed] = useState<number>(0);
  const [logHeight, setLogHeight] = useState<number>(DEFAULT_LOG_HEIGHT);
  const logRef = useRef<HTMLDivElement>(null);
  const tzLabel = getTimezoneLabel();

  useEffect(() => {
    if (status !== 'running' || !startedAt) return;
    const tick = () => setElapsed((Date.now() - startedAt) / 1000);
    tick();
    const id = setInterval(tick, 500);
    return () => clearInterval(id);
  }, [status, startedAt]);

  useEffect(() => {
    if (logRef.current && expanded) {
      logRef.current.scrollTop = logRef.current.scrollHeight;
    }
  }, [events.length, expanded]);

  const currentPhaseLabel = useMemo(() => {
    if (status === 'error') return error ?? 'Oracle run failed';
    if (status === 'done') return 'Oracle run complete';
    if (events.length === 0) return 'Starting oracle run…';
    return formatOracleEvent(events[events.length - 1]);
  }, [events, status, error]);

  const shown = events.slice(-MAX_VISIBLE_EVENTS);
  const truncated = events.length - shown.length;

  const handleResizeStart = (e: React.MouseEvent<HTMLDivElement>) => {
    e.preventDefault();
    const startY = e.clientY;
    const startHeight = logHeight;
    const onMove = (moveEvent: MouseEvent) => {
      const next = startHeight + (moveEvent.clientY - startY);
      setLogHeight(Math.min(MAX_LOG_HEIGHT, Math.max(MIN_LOG_HEIGHT, next)));
    };
    const onUp = () => {
      document.removeEventListener('mousemove', onMove);
      document.removeEventListener('mouseup', onUp);
      document.body.style.userSelect = '';
      document.body.style.cursor = '';
    };
    document.addEventListener('mousemove', onMove);
    document.addEventListener('mouseup', onUp);
    document.body.style.userSelect = 'none';
    document.body.style.cursor = 'ns-resize';
  };

  return (
    <div className="bg-[#121212] border border-gray-800 rounded-lg overflow-hidden">
      <button
        type="button"
        onClick={() => setExpanded((v) => !v)}
        className="w-full flex items-center justify-between px-4 py-2.5 hover:bg-[#181818] transition-colors"
      >
        <div className="flex items-center gap-2 min-w-0">
          {expanded ? (
            <ChevronDown size={14} className="text-gray-500 shrink-0" />
          ) : (
            <ChevronRight size={14} className="text-gray-500 shrink-0" />
          )}
          {status === 'running' ? (
            <Loader2 size={14} className="text-blue-400 animate-spin shrink-0" />
          ) : status === 'error' ? (
            <span className="text-red-400 shrink-0">⨯</span>
          ) : (
            <span className="text-green-400 shrink-0">✓</span>
          )}
          <span className="text-sm text-gray-300 truncate">{currentPhaseLabel}</span>
        </div>
        <div className="flex items-center gap-3 text-xs text-gray-500 shrink-0 ml-3">
          <span>{events.length} events</span>
          {startedAt && (
            <span className="tabular-nums">
              {status === 'running'
                ? `${elapsed.toFixed(1)}s`
                : `${(((events.at(-1)?.ts ?? Date.now() / 1000) * 1000 - startedAt) / 1000).toFixed(1)}s`}
            </span>
          )}
        </div>
      </button>

      {expanded && (
        <>
          <div
            ref={logRef}
            style={{ height: logHeight }}
            className="overflow-y-auto border-t border-gray-800 bg-[#0D0D0D] font-mono text-xs"
          >
            <div className="px-4 py-1 text-[10px] text-gray-600 border-b border-gray-900/70 sticky top-0 bg-[#0D0D0D] z-10">
              Timestamps in {tzLabel}
            </div>
            {truncated > 0 && (
              <div className="px-4 py-1.5 text-gray-600 italic border-b border-gray-900">
                … {truncated} earlier events hidden
              </div>
            )}
            {shown.length === 0 ? (
              <div className="px-4 py-3 text-gray-600">Waiting for first event…</div>
            ) : (
              shown.map((ev, i) => (
                <div
                  key={i}
                  className="px-4 py-1 flex gap-2 hover:bg-[#141414] border-b border-gray-900/50 last:border-b-0"
                >
                  <span className="text-gray-600 tabular-nums shrink-0">
                    {formatTimestamp(ev.ts)}
                  </span>
                  <span className="shrink-0 w-4 text-center">{phaseIcon(ev.phase)}</span>
                  <span className="text-gray-300 break-all">{formatOracleEvent(ev)}</span>
                </div>
              ))
            )}
            {status === 'error' && error && (
              <div className="px-4 py-2 text-red-400 border-t border-gray-900">
                Error: {error}
              </div>
            )}
          </div>
          <div
            onMouseDown={handleResizeStart}
            onDoubleClick={() => setLogHeight(DEFAULT_LOG_HEIGHT)}
            title="Drag to resize · double-click to reset"
            className="h-2 cursor-ns-resize bg-[#0D0D0D] border-t border-gray-800 hover:bg-[#181818] flex items-center justify-center group"
          >
            <div className="w-10 h-0.5 bg-gray-700 group-hover:bg-gray-500 rounded-full" />
          </div>
        </>
      )}
    </div>
  );
};

export default OracleProgress;
