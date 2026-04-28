import { SeedPrompt } from './prompts';

export type OracleTask = 'hallucination' | 'spurious-correlation';
export type OracleModel = 'qwen3-4b' | 'gemma-2-2b-it';

export interface OracleConfig {
  task: OracleTask;
  model: OracleModel;
  prompt: SeedPrompt | null;
  graphFileName: string | null;
  graphJson: unknown | null;
}

export const TASK_OPTIONS: { value: OracleTask; label: string }[] = [
  { value: 'hallucination', label: 'Hallucination' },
  { value: 'spurious-correlation', label: 'Spurious correlation' },
];

export const MODEL_OPTIONS: { value: OracleModel; label: string }[] = [
  { value: 'qwen3-4b', label: 'Qwen 3 4B' },
  { value: 'gemma-2-2b-it', label: 'Gemma 2 2B-IT' },
];

export const DEFAULT_ORACLE_CONFIG: OracleConfig = {
  task: 'hallucination',
  model: 'qwen3-4b',
  prompt: null,
  graphFileName: null,
  graphJson: null,
};

export function isConfigRunnable(cfg: OracleConfig): boolean {
  if (cfg.task === 'hallucination') {
    return cfg.prompt !== null;
  }
  // spurious-correlation: backend requires both promptId (from cfg.prompt.id)
  // and a graph in the payload.
  return cfg.prompt !== null && cfg.graphJson !== null;
}
