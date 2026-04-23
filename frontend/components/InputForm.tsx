/* components/InputForm.tsx */
import React, { useState, useRef, useEffect } from 'react';
import { Send } from 'lucide-react';
import { socketService } from '@/lib/WebSocketService';
import PromptPicker from './PromptPicker';

interface InputFormProps {
  onSubmit: (prompt: string, runId: string) => void;
  isRunActive: boolean;
}

const InputForm: React.FC<InputFormProps> = ({ onSubmit, isRunActive }) => {
  const [message, setMessage] = useState<string>('');
  const [isSocketConnected, setIsSocketConnected] = useState<boolean>(false);

  const textareaRef = useRef<HTMLTextAreaElement>(null);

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

  useEffect(() => {
    if (textareaRef.current) {
      textareaRef.current.style.height = 'auto';
      textareaRef.current.style.height = `${Math.min(textareaRef.current.scrollHeight, 200)}px`;
    }
  }, [message]);

  const sendMessage = (text: string) => {
    if (!text.trim() || isRunActive) return;

    const runId = `run-${Date.now()}-${Math.random().toString(36).slice(2, 8)}`;
    onSubmit(text, runId);
    setMessage('');

    if (socketService.isConnected()) {
      socketService.send('run_oracle', { runId, prompt: text });
    } else {
      alert('WebSocket connection lost. Please refresh the page.');
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') {
      e.preventDefault();
      sendMessage(message);
    }
  };

  const handlePromptSelect = (prompt: { text: string }) => {
    if (isRunActive) return;
    setMessage(prompt.text);
    textareaRef.current?.focus();
  };

  return (
    <div className="mt-auto">
      <PromptPicker onSelect={handlePromptSelect} disabled={isRunActive} />

      <div className="flex flex-col bg-[#1A1A1A] rounded-lg p-3 border border-gray-700">
        <div className="flex items-start">
          <textarea
            ref={textareaRef}
            value={message}
            onChange={(e) => setMessage(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder="Type a prompt or pick one above… (Ctrl+Enter to run)"
            className="flex-1 bg-transparent border-none outline-none resize-none text-gray-200 placeholder-gray-500 min-h-[40px] max-h-[200px] py-2"
            style={{ overflowY: 'auto' }}
            disabled={isRunActive}
          />

          <button
            onClick={() => sendMessage(message)}
            disabled={!message.trim() || isRunActive}
            className={`p-2 ml-2 rounded-md transition-all ${
              !message.trim() || isRunActive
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

        <div className="flex justify-between text-xs text-gray-500 mt-1 px-2">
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
          <div>
            {message.length > 0 && `${message.length} character${message.length !== 1 ? 's' : ''}`}
          </div>
        </div>
      </div>
    </div>
  );
};

export default InputForm;
