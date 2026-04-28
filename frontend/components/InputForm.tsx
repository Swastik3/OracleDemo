/* components/InputForm.tsx */
import React, { useState, useEffect } from 'react';
import { Send } from 'lucide-react';
import { socketService } from '@/lib/WebSocketService';
import { OracleConfig, isConfigRunnable } from '@/lib/oracleConfig';

interface InputFormProps {
  config: OracleConfig;
  onSubmit: (label: string, runId: string) => void;
  isRunActive: boolean;
}

const InputForm: React.FC<InputFormProps> = ({ config, onSubmit, isRunActive }) => {
  const [isSocketConnected, setIsSocketConnected] = useState<boolean>(false);

  useEffect(() => {
    if (socketService.isConnected()) setIsSocketConnected(true);

    const unsubConnect = socketService.on('connected', () => setIsSocketConnected(true));
    const unsubDisconnect = socketService.on('disconnected', () =>
      setIsSocketConnected(false),
    );

    return () => {
      unsubConnect();
      unsubDisconnect();
    };
  }, []);

  const runnable = isConfigRunnable(config);
  const canSend = runnable && !isRunActive && isSocketConnected;

  // Label that shows up as the user "message" in chat history.
  const summaryLabel = (() => {
    if (config.prompt) return config.prompt.text;
    if (config.graphFileName) return `Uploaded graph: ${config.graphFileName}`;
    return '';
  })();

  const placeholder = (() => {
    if (runnable) return summaryLabel;
    if (config.task === 'spurious-correlation') {
      return 'Pick a SPAR prompt (and a graph) in the config panel →';
    }
    return 'Pick a prompt in the config panel →';
  })();

  const sendMessage = () => {
    if (!canSend) return;

    const runId = `run-${Date.now()}-${Math.random().toString(36).slice(2, 8)}`;
    onSubmit(summaryLabel, runId);

    const payload: Record<string, unknown> = {
      runId,
      task: config.task,
      prompt: config.prompt?.text ?? null,
      promptId: config.prompt?.id ?? null,
      graph: config.graphJson ?? null,
      graphFileName: config.graphFileName ?? null,
    };
    if (config.task === 'hallucination') {
      payload.model = config.model;
    }
    socketService.send('run_oracle', payload);
  };

  return (
    <div className="sticky bottom-0 mt-auto pt-3 pb-2 bg-gradient-to-t from-[#0A0A0A] via-[#0A0A0A] to-transparent">
      <div className="flex flex-col bg-[#1A1A1A] rounded-lg p-3 border border-gray-700">
        <div className="flex items-start gap-2">
          <div
            className={`flex-1 text-sm py-2 px-1 whitespace-pre-wrap break-words ${
              runnable ? 'text-gray-200' : 'text-gray-500'
            }`}
          >
            {placeholder}
          </div>

          <button
            onClick={sendMessage}
            disabled={!canSend}
            className={`p-2 rounded-md transition-all flex-shrink-0 ${
              !canSend
                ? 'bg-blue-500/30 text-blue-300/50 cursor-not-allowed'
                : 'bg-blue-500 text-white hover:bg-blue-600'
            }`}
          >
            {isRunActive ? (
              <div className="w-5 h-5 border-2 border-t-blue-200 border-blue-500 rounded-full animate-spin"></div>
            ) : (
              <Send size={20} />
            )}
          </button>
        </div>

        <div className="flex justify-between text-xs text-gray-500 mt-2 px-2">
          <div>
            {isSocketConnected ? (
              <span className="flex items-center">
                <span className="w-2 h-2 bg-green-500 rounded-full mr-1"></span>
                Connected
              </span>
            ) : (
              <span className="flex items-center">
                <span className="w-2 h-2 bg-red-500 rounded-full mr-1"></span>
                Disconnected
              </span>
            )}
          </div>
          <div className="capitalize">
            {config.task.replace('-', ' ')} · {config.model}
          </div>
        </div>
      </div>
    </div>
  );
};

export default InputForm;
