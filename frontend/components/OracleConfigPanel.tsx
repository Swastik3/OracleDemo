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
    // Spurious-correlation: auto-load the bundled graph for the picked prompt.
    setGraphError(null);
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
      // Both tasks: derive the prompt from the graph's metadata so the user
      // can see what's being analyzed and the backend has a promptId for
      // routing. Hallucination uses metadata.prompt as the user message;
      // spurious's `_dataset_from_prompt_id` uses longest-prefix match on
      // the filename-sans-.json.
      const rawPrompt: string =
        (parsed?.metadata?.prompt as string | undefined) ?? '';
      if (!rawPrompt) {
        setGraphError('Graph JSON is missing metadata.prompt.');
        return;
      }
      const promptText = rawPrompt.replace(/^<bos>\s*/, '');
      const promptId = file.name.replace(/\.json$/i, '');
      const synthPrompt: SeedPrompt = {
        id: promptId,
        title: promptId,
        text: promptText,
      };
      onChange({
        ...config,
        prompt: synthPrompt,
        graphFileName: file.name,
        graphJson: parsed,
      });
      setGraphSource('uploaded');
    } catch (e) {
      setGraphError('Invalid JSON file.');
    }
  };

  const clearAll = () => {
    onChange({
      ...config,
      prompt: null,
      graphFileName: null,
      graphJson: null,
    });
    setGraphError(null);
    setGraphSource(null);
    if (fileInputRef.current) fileInputRef.current.value = '';
  };

  const openFilePicker = () => fileInputRef.current?.click();

  const isSpurious = config.task === 'spurious-correlation';
  const prompts = isSpurious ? SPURIOUS_PROMPTS : SEED_PROMPTS;
  const promptEmptyLabel = isSpurious
    ? 'Pick a prompt…'
    : 'Pick a sample prompt…';

  if (collapsed) {
    return (
      <aside className="flex-shrink-0 self-start sticky top-4">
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
    <aside className="w-80 flex-shrink-0 self-start sticky top-4">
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

        {/* Pick a prompt OR upload a graph. Both tasks share the same UX:
            picking a prompt runs the default flow (hallucination generates
            the graph via Neuronpedia; spurious auto-loads its bundled probe
            graph). Uploading a graph skips attribution and derives the
            prompt from `metadata.prompt`. */}
        <div className="mb-1">
          <label className="block text-xs uppercase tracking-wide text-gray-500 mb-1.5">
            Prompt &amp; graph
          </label>

          {graphSource === 'uploaded' ? (
            <>
              <div className="flex items-center justify-between gap-2 text-xs px-3 py-2 rounded-md border border-gray-700 bg-[#151515] text-gray-300">
                <span className="truncate">
                  <span className="text-gray-500">Uploaded · </span>
                  {config.graphFileName}
                </span>
                <button
                  type="button"
                  onClick={clearAll}
                  disabled={disabled}
                  className="text-gray-500 hover:text-red-400 disabled:opacity-50 flex-shrink-0"
                  aria-label="Remove graph"
                >
                  <X size={14} />
                </button>
              </div>
              {config.prompt?.text && (
                <p className="mt-2 text-xs text-gray-400">
                  <span className="text-gray-500">Prompt: </span>
                  {config.prompt.text}
                </p>
              )}
            </>
          ) : (
            <>
              <PromptPicker
                value={config.prompt}
                onSelect={handleSelectPrompt}
                prompts={prompts}
                disabled={disabled}
                emptyLabel={promptEmptyLabel}
              />

              {isSpurious && config.prompt && config.graphJson && config.graphFileName && (
                <div className="mt-1.5 flex items-center justify-between gap-2 text-xs px-3 py-2 rounded-md border border-gray-700 bg-[#151515] text-gray-400">
                  <span className="truncate">
                    Bundled · {config.graphFileName}
                  </span>
                  <button
                    type="button"
                    onClick={clearAll}
                    disabled={disabled}
                    className="text-gray-500 hover:text-red-400 disabled:opacity-50 flex-shrink-0"
                    aria-label="Clear selection"
                  >
                    <X size={14} />
                  </button>
                </div>
              )}

              {!config.prompt && (
                <>
                  <div className="my-2 flex items-center gap-2 text-xs text-gray-600">
                    <div className="flex-1 h-px bg-gray-800" />
                    <span>or</span>
                    <div className="flex-1 h-px bg-gray-800" />
                  </div>
                  <button
                    type="button"
                    onClick={openFilePicker}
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
                </>
              )}

              {config.prompt && !config.graphJson && (
                <button
                  type="button"
                  onClick={openFilePicker}
                  disabled={disabled}
                  className={`mt-1.5 w-full flex items-center justify-center gap-2 text-sm px-3 py-2 rounded-md border border-dashed transition-colors ${
                    disabled
                      ? 'border-gray-800 text-gray-600 cursor-not-allowed'
                      : 'border-gray-700 text-gray-400 hover:border-blue-500 hover:text-blue-300'
                  }`}
                >
                  <Upload size={14} />
                  Upload graph JSON
                </button>
              )}
            </>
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
            {isSpurious
              ? <>Pick a prompt to load its bundled graph, or upload your own graph JSON (prompt is read from <code>metadata.prompt</code>).</>
              : <>Pick a prompt to generate a graph via Neuronpedia, or upload your own graph JSON to skip attribution (prompt is read from <code>metadata.prompt</code>).</>}
          </p>
        </div>
      </div>
    </aside>
  );
};

export default OracleConfigPanel;
