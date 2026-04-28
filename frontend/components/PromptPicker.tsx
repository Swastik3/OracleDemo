import React, { useState, useRef, useEffect } from 'react';
import { ChevronDown } from 'lucide-react';
import { SeedPrompt } from '@/lib/prompts';

interface PromptPickerProps {
  value: SeedPrompt | null;
  onSelect: (prompt: SeedPrompt) => void;
  prompts: SeedPrompt[];
  disabled?: boolean;
  emptyLabel?: string;
}

const PromptPicker: React.FC<PromptPickerProps> = ({
  value,
  onSelect,
  prompts,
  disabled,
  emptyLabel,
}) => {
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
        <span
          className={`truncate pr-2 ${!value ? 'text-gray-500' : ''}`}
          title={value?.text}
        >
          {value
            ? value.title !== value.id
              ? value.title
              : value.text
            : emptyLabel ?? 'Pick a sample prompt…'}
        </span>
        <ChevronDown
          size={16}
          className={`flex-shrink-0 transition-transform ${open ? 'rotate-180' : ''}`}
        />
      </button>

      {open && (
        <div className="absolute top-full left-0 right-0 mt-2 max-h-80 overflow-y-auto rounded-md border border-gray-700 bg-[#1A1A1A] shadow-lg z-20">
          {prompts.map((p) => (
            <button
              key={p.id}
              type="button"
              onClick={() => {
                onSelect(p);
                setOpen(false);
              }}
              title={p.text}
              className={`block w-full text-left px-3 py-2 border-b border-gray-800 last:border-b-0 transition-colors ${
                value?.id === p.id
                  ? 'bg-[#222]'
                  : 'hover:bg-[#222]'
              }`}
            >
              <div
                className={`text-xs font-mono truncate ${
                  value?.id === p.id ? 'text-blue-300' : 'text-blue-300/70'
                }`}
              >
                {p.title}
              </div>
              <div className="text-xs text-gray-400 truncate mt-0.5">
                {p.text}
              </div>
            </button>
          ))}
        </div>
      )}
    </div>
  );
};

export default PromptPicker;
