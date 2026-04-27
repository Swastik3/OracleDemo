import React, { useState, useRef, useEffect } from 'react';
import { ChevronDown } from 'lucide-react';
import { SEED_PROMPTS, SeedPrompt } from '@/lib/prompts';

interface PromptPickerProps {
  value: SeedPrompt | null;
  onSelect: (prompt: SeedPrompt) => void;
  disabled?: boolean;
}

const PromptPicker: React.FC<PromptPickerProps> = ({ value, onSelect, disabled }) => {
  const [open, setOpen] = useState(false);
  const ref = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (!open) return;
    const handleClickOutside = (e: MouseEvent) => {
      if (ref.current && !ref.current.contains(e.target as Node)) {
        setOpen(false);
      }
    };
    const handleEscape = (e: KeyboardEvent) => {
      if (e.key === 'Escape') setOpen(false);
    };
    document.addEventListener('mousedown', handleClickOutside);
    document.addEventListener('keydown', handleEscape);
    return () => {
      document.removeEventListener('mousedown', handleClickOutside);
      document.removeEventListener('keydown', handleEscape);
    };
  }, [open]);

  return (
    <div ref={ref} className="relative flex-1">
      <button
        type="button"
        onClick={() => !disabled && setOpen((o) => !o)}
        disabled={disabled}
        className={`w-full flex items-center justify-between text-left text-sm px-3 py-2.5 rounded-md border bg-[#151515] transition-colors ${
          disabled
            ? 'border-gray-800 text-gray-600 cursor-not-allowed'
            : 'border-gray-700 text-gray-200 hover:border-blue-500'
        }`}
      >
        <span className={`truncate pr-2 ${!value ? 'text-gray-500' : ''}`}>
          {value ? value.text : 'Pick a sample prompt…'}
        </span>
        <ChevronDown
          size={16}
          className={`flex-shrink-0 transition-transform ${open ? 'rotate-180' : ''}`}
        />
      </button>

      {open && (
        <div className="absolute bottom-full left-0 right-0 mb-2 max-h-80 overflow-y-auto rounded-md border border-gray-700 bg-[#1A1A1A] shadow-lg z-20">
          {SEED_PROMPTS.map((p) => (
            <button
              key={p.id}
              type="button"
              onClick={() => {
                onSelect(p);
                setOpen(false);
              }}
              className={`block w-full text-left text-sm px-3 py-2 border-b border-gray-800 last:border-b-0 transition-colors ${
                value?.id === p.id
                  ? 'bg-[#222] text-blue-300'
                  : 'text-gray-300 hover:bg-[#222] hover:text-blue-300'
              }`}
            >
              {p.text}
            </button>
          ))}
        </div>
      )}
    </div>
  );
};

export default PromptPicker;
