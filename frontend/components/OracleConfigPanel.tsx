/* components/OracleConfigPanel.tsx */
import React, { useRef, useState } from 'react';
import { Settings2, Upload, X } from 'lucide-react';
import PromptPicker from './PromptPicker';
import {
  MODEL_OPTIONS,
  OracleConfig,
  OracleModel,
  OracleTask,
  TASK_OPTIONS,
} from '@/lib/oracleConfig';
import { SEED_PROMPTS, SPURIOUS_PROMPTS, SeedPrompt } from '@/lib/prompts';

interface OracleConfigPanelProps {
  config: OracleConfig;
  onChange: (next: OracleConfig) => void;
  disabled?: boolean;
}

type GraphSource = 'bundled' | 'uploaded';

const OracleConfigPanel: React.FC<OracleConfigPanelProps> = ({
  config,
  onChange,
  disabled,
}) => {
  const fileInputRef = useRef<HTMLInputElement>(null);
  const [graphError, setGraphError] = useState<string | null>(null);
  const [graphSource, setGraphSource] = useState<GraphSource | null>(
    config.graphJson ? 'uploaded' : null,
  );
  const [collapsed, setCollapsed] = useState<boolean>(false);

  const setTask = (task: OracleTask) => {
    if (task === config.task) return;
    // Reset prompt + graph on task change so we don't leak a hallucination
    // prompt into a spurious run (or vice-versa). Pin model to gemma-2-2b-it
    // when switching to spurious-correlation; leave it as-is for hallucination.
    onChange({
      ...config,
      task,
      model: task === 'spurious-correlation' ? 'gemma-2-2b-it' : config.model,
      prompt: null,
      graphJson: null,
      graphFileName: null,
    });
    setGraphError(null);
    setGraphSource(null);
    if (fileInputRef.current) fileInputRef.current.value = '';
  };

  const setModel = (model: OracleModel) => {
    onChange({ ...config, model });
  };

  const handleSelectPrompt = async (p: SeedPrompt) => {
    if (config.task !== 'spurious-correlation') {
      onChange({ ...config, prompt: p });
      return;
    }
    // Spurious-correlation: try to auto-load the bundled graph. If the user
    // already uploaded a graph, leave it in place — upload overrides bundled.
    setGraphError(null);
    if (graphSource === 'uploaded' && config.graphJson) {
      onChange({ ...config, prompt: p });
      return;
    }
    try {
      const r = await fetch(`/spurious_examples/${p.id}.json`);
      if (!r.ok) {
        onChange({
          ...config,
          prompt: p,
          graphJson: null,
          graphFileName: null,
        });
        setGraphSource(null);
        setGraphError(
          `No bundled graph for ${p.id}. Upload a graph JSON instead.`,
        );
        return;
      }
      const graphJson = await r.json();
      onChange({
        ...config,
        prompt: p,
        graphJson,
        graphFileName: `${p.id}.json`,
      });
      setGraphSource('bundled');
    } catch (e) {
      onChange({ ...config, prompt: p, graphJson: null, graphFileName: null });
      setGraphSource(null);
      setGraphError('Failed to fetch bundled graph. Upload a graph JSON instead.');
    }
  };

  const handleGraphFile = async (file: File) => {
    setGraphError(null);
    try {
      const text = await file.text();
      const parsed = JSON.parse(text);
      onChange({
        ...config,
        graphFileName: file.name,
        graphJson: parsed,
      });
      setGraphSource('uploaded');
    } catch (e) {
      setGraphError('Invalid JSON file.');
    }
  };

  const clearGraph = () => {
    onChange({ ...config, graphFileName: null, graphJson: null });
    setGraphError(null);
    setGraphSource(null);
    if (fileInputRef.current) fileInputRef.current.value = '';
  };

  const isSpurious = config.task === 'spurious-correlation';
  const prompts = isSpurious ? SPURIOUS_PROMPTS : SEED_PROMPTS;
  const promptEmptyLabel = isSpurious
    ? 'Pick a SPAR prompt…'
    : 'Pick a sample prompt…';

  if (collapsed) {
    return (
      <aside className="flex-shrink-0 self-start sticky top-4 ml-6 mr-2 mt-2">
        <button
          type="button"
          onClick={() => setCollapsed(false)}
          aria-label="Expand run config"
          title="Expand run config"
          className="rounded-lg border border-gray-700 bg-[#141414] p-2.5 hover:border-blue-500 hover:bg-[#181818] transition-colors"
        >
          <Settings2 size={18} className="text-blue-400" />
        </button>
      </aside>
    );
  }

  return (
    <aside className="w-80 flex-shrink-0 self-start sticky top-4 ml-6 mr-2 mt-2">
      <div className="rounded-lg border border-gray-700 bg-[#141414] p-4">
        <button
          type="button"
          onClick={() => setCollapsed(true)}
          aria-label="Collapse run config"
          title="Collapse run config"
          className="flex items-center gap-2 mb-4 w-full text-left rounded-md -m-1 p-1 hover:bg-[#1A1A1A] transition-colors"
        >
          <Settings2 size={16} className="text-blue-400" />
          <h2 className="text-sm font-semibold text-gray-200">Run config</h2>
        </button>

        {/* Task */}
        <div className="mb-4">
          <label className="block text-xs uppercase tracking-wide text-gray-500 mb-1.5">
            Task
          </label>
          <select
            value={config.task}
            disabled={disabled}
            onChange={(e) => setTask(e.target.value as OracleTask)}
            className={`w-full text-sm px-3 py-2 rounded-md border bg-[#151515] ${
              disabled
                ? 'border-gray-800 text-gray-600 cursor-not-allowed'
                : 'border-gray-700 text-gray-200 hover:border-blue-500'
            }`}
          >
            {TASK_OPTIONS.map((opt) => (
              <option key={opt.value} value={opt.value}>
                {opt.label}
              </option>
            ))}
          </select>
        </div>

        {/* Model — locked to gemma-2-2b-it for spurious-correlation */}
        <div className="mb-4">
          <label className="block text-xs uppercase tracking-wide text-gray-500 mb-1.5">
            Model
            {config.task === 'spurious-correlation' && (
              <span className="ml-2 normal-case tracking-normal text-gray-600">
                (pinned by task)
              </span>
            )}
          </label>
          <select
            value={config.model}
            disabled={disabled || config.task === 'spurious-correlation'}
            onChange={(e) => setModel(e.target.value as OracleModel)}
            className={`w-full text-sm px-3 py-2 rounded-md border bg-[#151515] ${
              disabled || config.task === 'spurious-correlation'
                ? 'border-gray-800 text-gray-600 cursor-not-allowed'
                : 'border-gray-700 text-gray-200 hover:border-blue-500'
            }`}
          >
            {MODEL_OPTIONS.map((opt) => (
              <option key={opt.value} value={opt.value}>
                {opt.label}
              </option>
            ))}
          </select>
        </div>

        {/* Prompt */}
        <div className="mb-4">
          <label className="block text-xs uppercase tracking-wide text-gray-500 mb-1.5">
            Prompt
          </label>
          <PromptPicker
            value={config.prompt}
            onSelect={handleSelectPrompt}
            prompts={prompts}
            disabled={disabled}
            emptyLabel={promptEmptyLabel}
          />
        </div>

        {/* Graph upload — only when spurious correlation */}
        {isSpurious && (
          <div className="mb-1">
            <div className="flex items-center justify-between mb-1.5">
              <label className="text-xs uppercase tracking-wide text-gray-500">
                Graph
              </label>
              {config.graphFileName && (
                <button
                  type="button"
                  onClick={clearGraph}
                  disabled={disabled}
                  className="text-gray-500 hover:text-red-400 disabled:opacity-50"
                  aria-label="Remove graph"
                >
                  <X size={14} />
                </button>
              )}
            </div>

            {config.graphFileName ? (
              <div className="text-xs px-3 py-2 rounded-md border border-gray-700 bg-[#151515] text-gray-300 truncate">
                {graphSource === 'bundled' ? 'Bundled · ' : 'Uploaded · '}
                {config.graphFileName}
              </div>
            ) : (
              <button
                type="button"
                onClick={() => fileInputRef.current?.click()}
                disabled={disabled}
                className={`w-full flex items-center justify-center gap-2 text-sm px-3 py-2 rounded-md border border-dashed transition-colors ${
                  disabled
                    ? 'border-gray-800 text-gray-600 cursor-not-allowed'
                    : 'border-gray-700 text-gray-400 hover:border-blue-500 hover:text-blue-300'
                }`}
              >
                <Upload size={14} />
                Upload graph JSON
              </button>
            )}

            <input
              ref={fileInputRef}
              type="file"
              accept="application/json,.json"
              className="hidden"
              onChange={(e) => {
                const f = e.target.files?.[0];
                if (f) handleGraphFile(f);
              }}
            />

            {graphError && (
              <p className="mt-1.5 text-xs text-red-400">{graphError}</p>
            )}
            <p className="mt-2 text-xs text-gray-500">
              Picking a prompt loads its bundled graph. Upload a JSON to use
              your own.
            </p>
          </div>
        )}
      </div>
    </aside>
  );
};

export default OracleConfigPanel;
