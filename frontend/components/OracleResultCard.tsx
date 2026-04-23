import React, { useState } from 'react';
import { ExternalLink, ChevronDown, ChevronRight } from 'lucide-react';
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
        <div className="bg-[#0D0D0D] border border-gray-800 rounded-md p-4 text-sm text-gray-300 whitespace-pre-wrap leading-relaxed max-h-96 overflow-y-auto">
          {result.report}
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
