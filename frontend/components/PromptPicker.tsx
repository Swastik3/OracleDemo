import React from 'react';
import { SEED_PROMPTS, SeedPrompt } from '@/lib/prompts';

interface PromptPickerProps {
  onSelect: (prompt: SeedPrompt) => void;
  disabled?: boolean;
}

const PromptPicker: React.FC<PromptPickerProps> = ({ onSelect, disabled }) => {
  const handleChange = (e: React.ChangeEvent<HTMLSelectElement>) => {
    const id = e.target.value;
    if (!id) return;
    const prompt = SEED_PROMPTS.find((p) => p.id === id);
    if (prompt) onSelect(prompt);
    e.target.value = '';
  };

  return (
    <div className="mb-3">
      <div className="text-xs text-gray-500 mb-2 px-1">Sample prompts</div>
      <select
        onChange={handleChange}
        disabled={disabled}
        defaultValue=""
        className={`w-full text-sm px-3 py-2 rounded-md border bg-[#151515] outline-none transition-colors ${
          disabled
            ? 'border-gray-800 text-gray-600 cursor-not-allowed'
            : 'border-gray-700 text-gray-300 hover:border-blue-500 focus:border-blue-500'
        }`}
      >
        <option value="" disabled>
          Pick a sample prompt…
        </option>
        {SEED_PROMPTS.map((p) => (
          <option key={p.id} value={p.id}>
            {p.text}
          </option>
        ))}
      </select>
    </div>
  );
};

export default PromptPicker;
