/* components/InputForm.tsx */
import React, { useState, useEffect } from 'react';
import { Send } from 'lucide-react';
import { socketService } from '@/lib/WebSocketService';
import PromptPicker from './PromptPicker';
import { SeedPrompt } from '@/lib/prompts';

interface InputFormProps {
  onSubmit: (prompt: string, runId: string) => void;
  isRunActive: boolean;
}

const InputForm: React.FC<InputFormProps> = ({ onSubmit, isRunActive }) => {
  const [selected, setSelected] = useState<SeedPrompt | null>(null);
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

  const sendMessage = () => {
    if (!selected || isRunActive) return;

    const runId = `run-${Date.now()}-${Math.random().toString(36).slice(2, 8)}`;
    onSubmit(selected.text, runId);

    if (socketService.isConnected()) {
      socketService.send('run_oracle', { runId, prompt: selected.text });
    } else {
      alert('WebSocket connection lost. Please refresh the page.');
    }

    setSelected(null);
  };

  return (
    <div className="sticky bottom-0 mt-auto pt-3 pb-2 bg-gradient-to-t from-[#0A0A0A] via-[#0A0A0A] to-transparent">
      <div className="flex flex-col bg-[#1A1A1A] rounded-lg p-3 border border-gray-700">
        <div className="flex items-center">
          <PromptPicker
            value={selected}
            onSelect={setSelected}
            disabled={isRunActive}
          />

          <button
            onClick={sendMessage}
            disabled={!selected || isRunActive}
            className={`p-2 ml-2 rounded-md transition-all ${
              !selected || isRunActive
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
        </div>
      </div>
    </div>
  );
};

export default InputForm;
