/* components/InputForm.tsx */
import React, { useState, useEffect, useRef } from 'react';
import { Send, FileJson, X } from 'lucide-react';
import { socketService } from '@/lib/WebSocketService';
import PromptPicker from './PromptPicker';
import { SeedPrompt } from '@/lib/prompts';

interface InputFormProps {
  onSubmit: (prompt: string, runId: string) => void;
  isRunActive: boolean;
}

interface UploadedGraph {
  file: File;
  json: any;
  promptId: string;
  modelId: string;
  slug: string;
  prompt?: string;
}

// Derive (promptId, modelId, prompt) from a parsed Neuronpedia attribution-graph
// JSON. The backend uses promptId to pick the dataset's "concern" text — so the
// slug must follow the SPAR `<dataset>-<subgroup>_<n>-<probe_type>` naming.
function deriveFromMetadata(json: any, fallbackName: string): {
  promptId: string;
  modelId: string;
  slug: string;
  prompt?: string;
} {
  const metadata = (json && json.metadata) || {};
  const slug: string = String(metadata.slug || '').trim();
  const modelId: string = String(metadata.scan || 'gemma-2-2b').trim();
  const prompt: string | undefined =
    typeof metadata.prompt === 'string' ? metadata.prompt : undefined;
  // promptId = slug if present, else the file's basename (stripped of .json).
  const promptId =
    slug || fallbackName.replace(/\.json$/i, '').trim() || 'unknown-graph';
  return { promptId, modelId, slug, prompt };
}

const InputForm: React.FC<InputFormProps> = ({ onSubmit, isRunActive }) => {
  const [selected, setSelected] = useState<SeedPrompt | null>(null);
  const [graph, setGraph] = useState<UploadedGraph | null>(null);
  const [graphError, setGraphError] = useState<string | null>(null);
  const [isSocketConnected, setIsSocketConnected] = useState<boolean>(false);
  const fileInputRef = useRef<HTMLInputElement>(null);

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

  const handleFileChange = async (e: React.ChangeEvent<HTMLInputElement>) => {
    setGraphError(null);
    const file = e.target.files?.[0];
    if (!file) return;
    // Selecting a file clears any text-prompt selection so the active mode
    // is unambiguous.
    setSelected(null);
    try {
      const text = await file.text();
      const json = JSON.parse(text);
      const { promptId, modelId, slug, prompt } = deriveFromMetadata(json, file.name);
      setGraph({ file, json, promptId, modelId, slug, prompt });
    } catch (err) {
      setGraphError(`Failed to parse JSON: ${(err as Error).message}`);
      setGraph(null);
    }
    // Reset the input so the same file can be re-picked after clearing.
    if (fileInputRef.current) fileInputRef.current.value = '';
  };

  const clearGraph = () => {
    setGraph(null);
    setGraphError(null);
  };

  const handlePromptSelect = (p: SeedPrompt) => {
    // Picking a text prompt clears any uploaded graph.
    setGraph(null);
    setGraphError(null);
    setSelected(p);
  };

  const sendMessage = () => {
    if (isRunActive) return;
    if (!selected && !graph) return;

    const runId = `run-${Date.now()}-${Math.random().toString(36).slice(2, 8)}`;

    if (graph) {
      // Spurious-correlation path: ship the parsed JSON + promptId so the
      // backend can route to run_spurious_correlation_demo.
      const displayLabel = graph.prompt
        ? `Spurious analysis: ${truncate(graph.prompt, 80)}`
        : `Spurious analysis: ${graph.file.name}`;
      onSubmit(displayLabel, runId);
      if (socketService.isConnected()) {
        socketService.send('run_oracle', {
          runId,
          task: 'spurious-correlation',
          model: graph.modelId || 'gemma-2-2b',
          promptId: graph.promptId,
          graph: graph.json,
          graphFileName: graph.file.name,
        });
      } else {
        alert('WebSocket connection lost. Please refresh the page.');
      }
      setGraph(null);
      return;
    }

    // Hallucination path: legacy text prompt.
    if (!selected) return;
    onSubmit(selected.text, runId);
    if (socketService.isConnected()) {
      socketService.send('run_oracle', {
        runId,
        task: 'hallucination',
        promptId: selected.id,
        prompt: selected.text,
      });
    } else {
      alert('WebSocket connection lost. Please refresh the page.');
    }
    setSelected(null);
  };

  const sendDisabled = isRunActive || (!selected && !graph);

  return (
    <div className="sticky bottom-0 mt-auto pt-3 pb-2 bg-gradient-to-t from-[#0A0A0A] via-[#0A0A0A] to-transparent">
      <div className="flex flex-col bg-[#1A1A1A] rounded-lg p-3 border border-gray-700">
        {graph ? (
          <div className="flex items-center justify-between gap-2 px-3 py-2.5 rounded-md border border-purple-700/60 bg-purple-900/15">
            <div className="flex items-center gap-2 min-w-0">
              <FileJson size={16} className="flex-shrink-0 text-purple-300" />
              <div className="min-w-0">
                <div className="text-sm text-purple-100 truncate">
                  {graph.file.name}
                </div>
                <div className="text-xs text-purple-300/70 truncate">
                  promptId: {graph.promptId} · model: {graph.modelId}
                </div>
              </div>
            </div>
            <button
              type="button"
              onClick={clearGraph}
              disabled={isRunActive}
              className="flex-shrink-0 p-1 rounded text-purple-300 hover:text-purple-100 hover:bg-purple-900/40 disabled:opacity-40 disabled:cursor-not-allowed"
              aria-label="Remove uploaded graph"
            >
              <X size={14} />
            </button>
          </div>
        ) : (
          <div className="flex items-center">
            <PromptPicker
              value={selected}
              onSelect={handlePromptSelect}
              disabled={isRunActive}
            />

            <button
              type="button"
              onClick={() => fileInputRef.current?.click()}
              disabled={isRunActive}
              className={`p-2 ml-2 rounded-md transition-colors border ${
                isRunActive
                  ? 'border-gray-800 text-gray-600 cursor-not-allowed'
                  : 'border-gray-700 text-gray-300 hover:border-purple-500 hover:text-purple-300'
              }`}
              title="Upload a probe attribution graph (.json) for the spurious-correlation oracle"
              aria-label="Upload graph JSON"
            >
              <FileJson size={20} />
            </button>

            <input
              ref={fileInputRef}
              type="file"
              accept="application/json,.json"
              onChange={handleFileChange}
              className="hidden"
            />

            <button
              onClick={sendMessage}
              disabled={sendDisabled}
              className={`p-2 ml-2 rounded-md transition-all ${
                sendDisabled
                  ? 'bg-blue-500/30 text-blue-300/50 cursor-not-allowed'
                  : 'bg-blue-500 text-white hover:bg-blue-600'
              }`}
            >
              {isRunActive ? (
                <div className="w-5 h-5 border-2 border-t-blue-200 border-blue-500 rounded-full animate-spin" />
              ) : (
                <Send size={20} />
              )}
            </button>
          </div>
        )}

        {graph && (
          <div className="flex items-center justify-end mt-2">
            <button
              onClick={sendMessage}
              disabled={sendDisabled}
              className={`px-3 py-1.5 rounded-md text-sm transition-all ${
                sendDisabled
                  ? 'bg-purple-500/20 text-purple-300/50 cursor-not-allowed'
                  : 'bg-purple-600 text-white hover:bg-purple-700'
              }`}
            >
              {isRunActive ? 'Running…' : 'Run spurious-correlation oracle'}
            </button>
          </div>
        )}

        {graphError && (
          <div className="mt-2 text-xs text-red-400 px-2">{graphError}</div>
        )}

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

function truncate(s: string, n: number): string {
  return s.length > n ? `${s.slice(0, n - 1)}…` : s;
}

export default InputForm;
