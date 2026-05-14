import React, { useEffect, useState } from 'react';
import {
  ExternalLink,
  ChevronDown,
  ChevronRight,
  Maximize2,
  Download,
  X,
} from 'lucide-react';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import { JudgeFeature, JudgeResult, OracleResultPayload } from '@/lib/oracleEvents';

interface OracleResultCardProps {
  result: OracleResultPayload;
}

const predictionStyle = (prediction: string) => {
  const p = prediction.toUpperCase();
  if (p.includes('HALLUCIN')) {
    return 'bg-red-500/15 text-red-300 border-red-500/40';
  }
  if (p.includes('FAITHFUL') || p.includes('OK') || p.includes('CORRECT')) {
    return 'bg-green-500/15 text-green-300 border-green-500/40';
  }
  return 'bg-yellow-500/15 text-yellow-300 border-yellow-500/40';
};

const dominantStyle = (dominant?: string) => {
  switch ((dominant || '').toLowerCase()) {
    case 'spurious':
      return 'bg-orange-500/15 text-orange-300 border-orange-500/40';
    case 'causal':
      return 'bg-emerald-500/15 text-emerald-300 border-emerald-500/40';
    case 'mixed':
      return 'bg-yellow-500/15 text-yellow-300 border-yellow-500/40';
    case 'none':
    default:
      return 'bg-gray-500/15 text-gray-300 border-gray-500/40';
  }
};

const dominantLabel = (dominant?: string) => {
  switch ((dominant || '').toLowerCase()) {
    case 'spurious':
      return 'SPURIOUS-DOMINANT';
    case 'causal':
      return 'CAUSAL-DOMINANT';
    case 'mixed':
      return 'MIXED';
    case 'none':
      return 'INCONCLUSIVE';
    default:
      return (dominant || 'UNKNOWN').toUpperCase();
  }
};

const SpuriousFractionBar: React.FC<{ value: number | null | undefined }> = ({ value }) => {
  if (typeof value !== 'number') {
    return (
      <div className="text-xs text-gray-500">
        spurious_fraction: <span className="italic">unavailable</span>
      </div>
    );
  }
  const dotColor = value >= 0.5 ? 'bg-orange-400' : 'bg-emerald-400';
  return (
    <div className="flex items-center gap-2 text-xs text-gray-400">
      <span className={`w-1.5 h-1.5 rounded-full ${dotColor}`} />
      <span>
        Spurious fraction{' '}
        <span className="font-mono text-gray-200">{value.toFixed(2)}</span>
        <span className="text-gray-600"> / 0.50</span>
      </span>
    </div>
  );
};

const FeatureList: React.FC<{
  title: string;
  count: number | undefined;
  features: JudgeFeature[] | undefined;
  accent: string;
}> = ({ title, count, features, accent }) => {
  const [open, setOpen] = useState<boolean>(false);
  const n = count ?? features?.length ?? 0;
  const items = features ?? [];
  return (
    <div className="border border-gray-800 rounded-md overflow-hidden">
      <button
        type="button"
        onClick={() => setOpen((v) => !v)}
        className="w-full flex items-center justify-between gap-2 px-3 py-2 bg-[#181818] hover:bg-[#1e1e1e] transition-colors text-sm"
      >
        <span className="flex items-center gap-2">
          {open ? <ChevronDown size={14} /> : <ChevronRight size={14} />}
          <span className={accent}>{title}</span>
          <span className="text-gray-500 font-mono">({n})</span>
        </span>
      </button>
      {open && (
        <div className="bg-[#0D0D0D] border-t border-gray-800 max-h-64 overflow-y-auto">
          {items.length === 0 ? (
            <div className="px-3 py-2 text-xs text-gray-500 italic">none</div>
          ) : (
            <ul className="divide-y divide-gray-800/60">
              {items.map((f, i) => (
                <li key={`${f.id}-${i}`} className="px-3 py-2 text-xs">
                  <div className="font-mono text-gray-300">{f.id}</div>
                  {f.label && (
                    <div className="text-gray-200">{f.label}</div>
                  )}
                  {f.reason && (
                    <div className="text-gray-500 italic mt-0.5">{f.reason}</div>
                  )}
                </li>
              ))}
            </ul>
          )}
        </div>
      )}
    </div>
  );
};

const isSpuriousRun = (result: OracleResultPayload): boolean =>
  result.task === 'spurious-correlation' ||
  (!!result.judge && result.judge.judge_skipped !== true) ||
  typeof result.spuriousFraction === 'number';

const downloadSvg = (svg: string, filename: string) => {
  const blob = new Blob([svg], { type: 'image/svg+xml' });
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = filename;
  document.body.appendChild(a);
  a.click();
  document.body.removeChild(a);
  URL.revokeObjectURL(url);
};

const SvgModal: React.FC<{
  svg: string;
  filename: string;
  onClose: () => void;
}> = ({ svg, filename, onClose }) => {
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (e.key === 'Escape') onClose();
    };
    document.addEventListener('keydown', onKey);
    const prevOverflow = document.body.style.overflow;
    document.body.style.overflow = 'hidden';
    return () => {
      document.removeEventListener('keydown', onKey);
      document.body.style.overflow = prevOverflow;
    };
  }, [onClose]);

  return (
    <div
      className="fixed inset-0 z-50 bg-black/80 flex flex-col"
      onClick={onClose}
    >
      <div className="flex items-center justify-end gap-2 p-3">
        <button
          type="button"
          onClick={(e) => {
            e.stopPropagation();
            downloadSvg(svg, filename);
          }}
          className="flex items-center gap-1.5 text-sm px-3 py-1.5 rounded-md bg-[#1A1A1A] border border-gray-700 text-gray-200 hover:bg-[#222]"
        >
          <Download size={14} />
          Download
        </button>
        <button
          type="button"
          onClick={onClose}
          aria-label="Close"
          className="p-1.5 rounded-md bg-[#1A1A1A] border border-gray-700 text-gray-200 hover:bg-[#222]"
        >
          <X size={16} />
        </button>
      </div>
      <div
        className="flex-1 overflow-auto bg-white m-4 rounded-md p-4 [&>svg]:max-w-full [&>svg]:h-auto"
        onClick={(e) => e.stopPropagation()}
        dangerouslySetInnerHTML={{ __html: svg }}
      />
    </div>
  );
};

const OracleResultCard: React.FC<OracleResultCardProps> = ({ result }) => {
  const [svgOpen, setSvgOpen] = useState<boolean>(true);
  const [svgFullscreen, setSvgFullscreen] = useState<boolean>(false);
  const confidencePct = Math.round(result.confidence * 100);
  const spurious = isSpuriousRun(result);
  const judge: JudgeResult | undefined = result.judge;
  const dominant = result.judgeDominant ?? judge?.dominant;
  const svgFilename = `circuit-${result.runId ?? result.promptId ?? 'oracle'}.svg`;

  return (
    <div className="bg-[#121212] border border-gray-800 rounded-lg p-5 space-y-4">
      {spurious ? (
        <div className="space-y-3">
          <div className="flex flex-wrap items-center gap-3">
            <div
              className={`px-3 py-1.5 rounded-md border text-sm font-semibold tracking-wide ${dominantStyle(
                dominant,
              )}`}
            >
              {dominantLabel(dominant)}
            </div>
            {result.dataset && (
              <div className="px-2 py-1 rounded text-xs font-mono bg-[#1A1A1A] border border-gray-800 text-gray-400">
                {result.dataset}
              </div>
            )}
            {result.promptId && (
              <div className="px-2 py-1 rounded text-xs font-mono bg-[#1A1A1A] border border-gray-800 text-gray-500 truncate max-w-[60ch]">
                {result.promptId}
              </div>
            )}
            {typeof result.cost === 'number' && (
              <div className="text-xs text-gray-500 ml-auto tabular-nums">
                ${result.cost.toFixed(3)}
              </div>
            )}
          </div>
          <SpuriousFractionBar value={result.spuriousFraction ?? judge?.spurious_fraction} />
          {judge?.notes && (
            <div className="text-xs text-gray-400 italic px-1">
              Judge: {judge.notes}
            </div>
          )}
          {judge?.judge_skipped && judge?.error && (
            <div className="text-xs text-yellow-400/90 px-1">
              Judge skipped: {judge.error}
            </div>
          )}
        </div>
      ) : (
        <div className="flex flex-wrap items-center gap-3">
          <div
            className={`px-3 py-1.5 rounded-md border text-sm font-semibold tracking-wide ${predictionStyle(
              result.prediction,
            )}`}
          >
            {result.prediction}
          </div>
          <div className="px-3 py-1.5 rounded-md border border-blue-500/40 bg-blue-500/10 text-blue-200 text-sm font-semibold tabular-nums">
            Confidence: {confidencePct}%
            {typeof result.score === 'number' && (
              <span className="text-blue-300/60 font-normal ml-2">
                (score {result.score.toFixed(1)}/10)
              </span>
            )}
          </div>
          {typeof result.cost === 'number' && (
            <div className="text-xs text-gray-500 ml-auto tabular-nums">
              ${result.cost.toFixed(3)}
            </div>
          )}
        </div>
      )}

      {result.report && (
        <div className="bg-[#0D0D0D] border border-gray-800 rounded-md p-4 text-sm text-gray-300 leading-relaxed max-h-96 overflow-y-auto">
          <ReactMarkdown
            remarkPlugins={[remarkGfm]}
            components={{
              h1: ({ children }) => (
                <h1 className="text-lg font-semibold text-gray-100 mt-4 mb-2 first:mt-0">
                  {children}
                </h1>
              ),
              h2: ({ children }) => (
                <h2 className="text-base font-semibold text-gray-100 mt-4 mb-2 first:mt-0">
                  {children}
                </h2>
              ),
              h3: ({ children }) => (
                <h3 className="text-sm font-semibold text-gray-100 mt-3 mb-1.5 first:mt-0">
                  {children}
                </h3>
              ),
              p: ({ children }) => <p className="my-2 first:mt-0 last:mb-0">{children}</p>,
              strong: ({ children }) => (
                <strong className="font-semibold text-gray-100">{children}</strong>
              ),
              em: ({ children }) => <em className="italic text-gray-200">{children}</em>,
              a: ({ children, href }) => (
                <a
                  href={href}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="text-blue-400 hover:text-blue-300 underline"
                >
                  {children}
                </a>
              ),
              ul: ({ children }) => (
                <ul className="list-disc pl-5 my-2 space-y-0.5">{children}</ul>
              ),
              ol: ({ children }) => (
                <ol className="list-decimal pl-5 my-2 space-y-0.5">{children}</ol>
              ),
              li: ({ children }) => <li className="leading-relaxed">{children}</li>,
              code: ({ inline, children, ...props }: any) =>
                inline ? (
                  <code
                    className="px-1 py-0.5 rounded bg-[#1a1a1a] text-blue-300 text-[0.85em] font-mono"
                    {...props}
                  >
                    {children}
                  </code>
                ) : (
                  <code
                    className="block font-mono text-[0.85em] text-gray-200"
                    {...props}
                  >
                    {children}
                  </code>
                ),
              pre: ({ children }) => (
                <pre className="bg-[#1a1a1a] border border-gray-800 rounded-md p-3 overflow-x-auto my-3 text-xs">
                  {children}
                </pre>
              ),
              blockquote: ({ children }) => (
                <blockquote className="border-l-2 border-gray-700 pl-3 my-2 text-gray-400 italic">
                  {children}
                </blockquote>
              ),
              hr: () => <hr className="my-4 border-gray-800" />,
              table: ({ children }) => (
                <div className="overflow-x-auto my-3">
                  <table className="min-w-full border-collapse border border-gray-800 text-xs">
                    {children}
                  </table>
                </div>
              ),
              th: ({ children }) => (
                <th className="border border-gray-800 px-2 py-1 text-left bg-[#1a1a1a] font-semibold text-gray-100">
                  {children}
                </th>
              ),
              td: ({ children }) => (
                <td className="border border-gray-800 px-2 py-1 align-top">{children}</td>
              ),
            }}
          >
            {result.report}
          </ReactMarkdown>
        </div>
      )}

      {spurious && judge && !judge.judge_skipped && (
        <div className="space-y-2">
          <div className="text-xs uppercase tracking-wide text-gray-500 px-1">
            Judge — feature classification{' '}
            {judge.judge_model && (
              <span className="font-mono normal-case text-gray-600">
                ({judge.judge_model})
              </span>
            )}
          </div>
          <FeatureList
            title="Spurious features"
            count={judge.n_spurious}
            features={judge.spurious_features}
            accent="text-orange-300"
          />
          <FeatureList
            title="Causal features"
            count={judge.n_causal}
            features={judge.causal_features}
            accent="text-emerald-300"
          />
          <FeatureList
            title="Other features"
            count={judge.n_other}
            features={judge.other_features}
            accent="text-gray-400"
          />
        </div>
      )}

      {result.circuitSvg && (
        <div className="border border-gray-800 rounded-md overflow-hidden">
          <div className="flex items-center bg-[#181818]">
            <button
              type="button"
              onClick={() => setSvgOpen((v) => !v)}
              className="flex-1 flex items-center gap-2 px-4 py-2 hover:bg-[#1e1e1e] transition-colors text-sm text-gray-300"
            >
              {svgOpen ? (
                <ChevronDown size={14} className="text-gray-500" />
              ) : (
                <ChevronRight size={14} className="text-gray-500" />
              )}
              <span>Attribution circuit</span>
            </button>
            <button
              type="button"
              onClick={() => setSvgFullscreen(true)}
              title="Expand"
              aria-label="Expand circuit"
              className="px-2 py-2 text-gray-400 hover:text-gray-200 hover:bg-[#1e1e1e] transition-colors"
            >
              <Maximize2 size={14} />
            </button>
            <button
              type="button"
              onClick={() => downloadSvg(result.circuitSvg!, svgFilename)}
              title="Download SVG"
              aria-label="Download circuit SVG"
              className="px-3 py-2 text-gray-400 hover:text-gray-200 hover:bg-[#1e1e1e] transition-colors"
            >
              <Download size={14} />
            </button>
          </div>
          {svgOpen && (
            <div
              role="button"
              tabIndex={0}
              onClick={() => setSvgFullscreen(true)}
              onKeyDown={(e) => {
                if (e.key === 'Enter' || e.key === ' ') setSvgFullscreen(true);
              }}
              title="Click to expand"
              className="bg-white p-4 max-h-[32rem] overflow-auto cursor-zoom-in [&>svg]:max-w-full [&>svg]:h-auto"
              dangerouslySetInnerHTML={{ __html: result.circuitSvg }}
            />
          )}
          {svgFullscreen && (
            <SvgModal
              svg={result.circuitSvg}
              filename={svgFilename}
              onClose={() => setSvgFullscreen(false)}
            />
          )}
        </div>
      )}

      {result.graphUrl && (
        <a
          href={result.graphUrl}
          target="_blank"
          rel="noopener noreferrer"
          className="inline-flex items-center gap-1.5 text-sm text-blue-400 hover:text-blue-300 hover:underline"
        >
          View attribution graph on Neuronpedia
          <ExternalLink size={13} />
        </a>
      )}
    </div>
  );
};

export default OracleResultCard;
