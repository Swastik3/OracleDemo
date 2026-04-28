/* app/page.tsx */
'use client';

import './globals.css';
import { useState, useRef, useEffect, useCallback } from 'react';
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

  const messagesEndRef = useRef<HTMLDivElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [items]);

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
    <div className="flex min-h-screen bg-[#0A0A0A] text-gray-100 justify-center">
      <div className="flex flex-col p-4 max-w-5xl w-4/5">
        <div className="flex justify-center items-center mb-8">
          <h1 className="text-3xl font-bold text-center text-white">Circuit Oracle</h1>
        </div>
        <div className="border-b border-gray-600 mb-8"></div>

        <ChatMessages items={items} messagesEndRef={messagesEndRef} />

        <InputForm
          config={config}
          onSubmit={handleSubmit}
          isRunActive={isRunActive}
        />
      </div>

      <OracleConfigPanel
        config={config}
        onChange={setConfig}
        disabled={isRunActive}
      />
    </div>
  );
}
