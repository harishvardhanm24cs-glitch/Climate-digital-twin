import React from 'react';
import { SourceStatus, ConnectionIndicator } from './SourceStatus';

export interface SourceData {
  key: string;
  name: string;
  type: str;
  resolution: str;
  coverage: str;
  status: str;
  fileCount: number;
  lastUpdated: str;
  enabled: boolean;
}

interface SourceCardProps {
  source: SourceData;
  onSelectDetails: (key: string) => void;
}

export const SourceCard: React.FC<SourceCardProps> = ({ source, onSelectDetails }) => {
  const isPlaceholder = source.status === "NOT_CONFIGURED" || source.status === "FUTURE_INTEGRATION";

  return (
    <div 
      className={`relative rounded-xl p-5 border transition-all duration-300 ${
        isPlaceholder 
          ? "bg-[#111C2D]/50 border-slate-800 opacity-60 grayscale hover:grayscale-0" 
          : "bg-[#16253A]/80 border-slate-700/60 shadow-xl hover:shadow-cyan-500/10 hover:border-cyan-500/50 backdrop-blur-md"
      }`}
    >
      <div className="flex items-center justify-between mb-3">
        <div className="flex items-center space-x-3">
          <ConnectionIndicator status={source.status} />
          <h3 className="text-lg font-bold text-slate-100 tracking-wide">{source.name}</h3>
        </div>
        <SourceStatus status={source.status} />
      </div>

      <div className="grid grid-cols-2 gap-3 my-4 text-xs text-slate-300">
        <div className="bg-[#08111F]/60 p-2.5 rounded-lg border border-slate-800">
          <span className="block text-slate-400 font-medium mb-0.5">Dataset Type</span>
          <span className="font-semibold text-cyan-400">{source.type}</span>
        </div>
        <div className="bg-[#08111F]/60 p-2.5 rounded-lg border border-slate-800">
          <span className="block text-slate-400 font-medium mb-0.5">Resolution</span>
          <span className="font-semibold text-slate-200">{source.resolution}</span>
        </div>
        <div className="bg-[#08111F]/60 p-2.5 rounded-lg border border-slate-800">
          <span className="block text-slate-400 font-medium mb-0.5">Coverage</span>
          <span className="font-semibold text-slate-200">{source.coverage}</span>
        </div>
        <div className="bg-[#08111F]/60 p-2.5 rounded-lg border border-slate-800">
          <span className="block text-slate-400 font-medium mb-0.5">File Archives</span>
          <span className="font-semibold text-emerald-400">{source.fileCount.toLocaleString()} files</span>
        </div>
      </div>

      <div className="flex items-center justify-between pt-3 border-t border-slate-800/80 text-xs">
        <span className="text-slate-400">Updated: {source.lastUpdated}</span>
        <div className="flex space-x-2">
          {!isPlaceholder ? (
            <>
              <button 
                onClick={() => onSelectDetails(source.key)}
                className="px-3 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-200 font-medium transition-colors border border-slate-700"
              >
                Details
              </button>
              <button 
                className="px-3 py-1.5 rounded-lg bg-cyan-600 hover:bg-cyan-500 text-white font-semibold shadow-md shadow-cyan-600/30 transition-all"
              >
                Import Sync
              </button>
            </>
          ) : (
            <span className="px-3 py-1.5 rounded-lg bg-slate-900 text-slate-500 font-semibold border border-slate-800">
              Coming Soon
            </span>
          )}
        </div>
      </div>
    </div>
  );
};
