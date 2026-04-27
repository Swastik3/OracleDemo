import React, { useState } from 'react';
import { ExternalLink, ChevronDown, ChevronRight } from 'lucide-react';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import { OracleResultPayload } from '@/lib/oracleEvents';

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

const OracleResultCard: React.FC<OracleResultCardProps> = ({ result }) => {
  const [svgOpen, setSvgOpen] = useState<boolean>(true);
  const confidencePct = Math.round(result.confidence * 100);

  return (
    <div className="bg-[#121212] border border-gray-800 rounded-lg p-5 space-y-4">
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

      {result.circuitSvg && (
        <div className="border border-gray-800 rounded-md overflow-hidden">
          <button
            type="button"
            onClick={() => setSvgOpen((v) => !v)}
            className="w-full flex items-center gap-2 px-4 py-2 bg-[#181818] hover:bg-[#1e1e1e] transition-colors text-sm text-gray-300"
          >
            {svgOpen ? (
              <ChevronDown size={14} className="text-gray-500" />
            ) : (
              <ChevronRight size={14} className="text-gray-500" />
            )}
            <span>Attribution circuit</span>
          </button>
          {svgOpen && (
            <div
              className="bg-white p-4 overflow-auto max-h-[32rem] [&>svg]:max-w-full [&>svg]:h-auto"
              dangerouslySetInnerHTML={{ __html: result.circuitSvg }}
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
