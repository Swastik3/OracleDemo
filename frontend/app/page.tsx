/* app/page.tsx */
'use client';

import './globals.css';
import { useState, useEffect, useCallback } from 'react';
import ChatMessages from '@/components/ChatMessages';
import InputForm from '@/components/InputForm';
import OracleConfigPanel from '@/components/OracleConfigPanel';
import { socketService } from '@/lib/WebSocketService';
import {
  OracleEvent,
  OracleResultPayload,
  OracleErrorPayload,
} from '@/lib/oracleEvents';
import { DEFAULT_ORACLE_CONFIG, OracleConfig } from '@/lib/oracleConfig';

export type ChatItem =
  | { kind: 'user'; runId: string; prompt: string }
  | {
      kind: 'progress';
      runId: string;
      events: OracleEvent[];
      status: 'running' | 'done' | 'error';
      error?: string;
      startedAt: number;
    }
  | { kind: 'result'; runId: string; result: OracleResultPayload };

export default function Home() {
  const [items, setItems] = useState<ChatItem[]>([]);
  const [activeRunId, setActiveRunId] = useState<string | null>(null);
  const [config, setConfig] = useState<OracleConfig>(DEFAULT_ORACLE_CONFIG);

  const handleSubmit = useCallback((label: string, runId: string) => {
    const now = Date.now();
    setItems((prev) => [
      ...prev,
      { kind: 'user', runId, prompt: label },
      { kind: 'progress', runId, events: [], status: 'running', startedAt: now },
    ]);
    setActiveRunId(runId);
  }, []);

  useEffect(() => {
    const unsubEvent = socketService.on('oracle_event', (data: OracleEvent) => {
      if (!data || !data.runId) return;
      setItems((prev) =>
        prev.map((item) =>
          item.kind === 'progress' && item.runId === data.runId
            ? { ...item, events: [...item.events, data] }
            : item,
        ),
      );
    });

    const unsubResult = socketService.on(
      'oracle_result',
      (data: OracleResultPayload) => {
        if (!data || !data.runId) return;
        setItems((prev) => {
          const updated = prev.map((item) =>
            item.kind === 'progress' && item.runId === data.runId
              ? { ...item, status: 'done' as const }
              : item,
          );
          return [...updated, { kind: 'result', runId: data.runId, result: data }];
        });
        setActiveRunId((curr) => (curr === data.runId ? null : curr));
      },
    );

    const unsubError = socketService.on(
      'oracle_error',
      (data: OracleErrorPayload) => {
        if (!data || !data.runId) return;
        setItems((prev) =>
          prev.map((item) =>
            item.kind === 'progress' && item.runId === data.runId
              ? { ...item, status: 'error' as const, error: data.message }
              : item,
          ),
        );
        setActiveRunId((curr) => (curr === data.runId ? null : curr));
      },
    );

    return () => {
      unsubEvent();
      unsubResult();
      unsubError();
    };
  }, []);

  const isRunActive = activeRunId !== null;

  return (
    <div className="bg-[#0A0A0A] text-gray-100 h-screen overflow-hidden">
      <div className="mx-auto max-w-7xl flex gap-6 p-4 h-screen">
        <div className="flex-1 min-w-0 flex flex-col h-full">
          <div className="flex justify-center items-center mb-8">
            <h1 className="text-3xl font-bold text-center text-white">Circuit Oracle</h1>
          </div>
          <div className="border-b border-gray-600 mb-8"></div>

          {/* Internal scroll on the chat list so InputForm stays pinned at
              the bottom of the column without relying on document scroll. */}
          <div className="flex-1 min-h-0 overflow-y-auto -mr-2 pr-2">
            <ChatMessages items={items} />
          </div>

          <InputForm
            config={config}
            onSubmit={handleSubmit}
            isRunActive={isRunActive}
          />
        </div>

        <div className="self-start max-h-full overflow-y-auto">
          <OracleConfigPanel
            config={config}
            onChange={setConfig}
            disabled={isRunActive}
          />
        </div>
      </div>
    </div>
  );
}
