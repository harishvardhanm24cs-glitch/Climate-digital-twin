import React from 'react';
import { ImportProgress } from './ImportProgress';

export interface AcquisitionDataset {
  id: string;
  name: string;
  source: string;
  fileType: string;
  coverage: string;
  resolution: string;
  fileSizeMb: number;
  status: 'Imported' | 'Ready' | 'Importing' | 'Failed' | 'Waiting';
  progressPct: number;
  variablesCount: number;
  dimensionsSummary: string;
}

interface DatasetCardProps {
  dataset: AcquisitionDataset;
  onSelectPreview: (dataset: AcquisitionDataset) => void;
}

export const DatasetCard: React.FC<DatasetCardProps> = ({ dataset, onSelectPreview }) => {
  let statusBadgeClass = "bg-slate-900 text-slate-400 border-slate-800";
  let statusDot = "⚪";

  if (dataset.status === "Imported") {
    statusBadgeClass = "bg-emerald-950/80 text-emerald-400 border-emerald-800/60";
    statusDot = "✓";
  } else if (dataset.status === "Ready") {
    statusBadgeClass = "bg-cyan-950/80 text-cyan-400 border-cyan-800/60";
    statusDot = "🔵";
  } else if (dataset.status === "Importing") {
    statusBadgeClass = "bg-amber-950/80 text-amber-400 border-amber-800/60";
    statusDot = "🟡";
  } else if (dataset.status === "Failed") {
    statusBadgeClass = "bg-red-950/80 text-red-400 border-red-800/60";
    statusDot = "🔴";
  }

  const isWaiting = dataset.status === "Waiting";

  return (
    <div className={`rounded-xl p-5 border transition-all duration-300 ${
      isWaiting 
        ? "bg-[#111C2D]/50 border-slate-800 opacity-60" 
        : "bg-[#16253A]/80 border-slate-700/60 shadow-xl hover:shadow-cyan-500/10 backdrop-blur-md"
    }`}>
      <div className="flex items-center justify-between mb-3">
        <span className="text-xs font-semibold text-cyan-400 tracking-wider uppercase">{dataset.source}</span>
        <span className={`px-2.5 py-1 text-xs font-semibold rounded-full border ${statusBadgeClass}`}>
          {statusDot} {dataset.status}
        </span>
      </div>

      <h3 className="text-md font-bold text-slate-100 mb-2">{dataset.name}</h3>

      <div className="grid grid-cols-2 gap-2 my-3 text-xs text-slate-300">
        <div className="bg-[#08111F]/60 p-2 rounded-lg border border-slate-800">
          <span className="text-slate-500 block">Format</span>
          <span className="font-semibold text-slate-200">{dataset.fileType}</span>
        </div>
        <div className="bg-[#08111F]/60 p-2 rounded-lg border border-slate-800">
          <span className="text-slate-500 block">File Size</span>
          <span className="font-semibold text-emerald-400">{(dataset.fileSizeMb / 1024).toFixed(2)} GB</span>
        </div>
      </div>

      <div className="mb-4">
        <div className="flex justify-between text-xs text-slate-400 mb-1">
          <span>Import Progress</span>
          <span className="font-mono">{dataset.progressPct}%</span>
        </div>
        <ImportProgress progressPct={dataset.progressPct} status={dataset.status} />
      </div>

      <div className="flex items-center justify-between pt-3 border-t border-slate-800 text-xs">
        <span className="text-slate-400">{dataset.dimensionsSummary}</span>
        <div className="flex space-x-2">
          {!isWaiting ? (
            <>
              <button 
                onClick={() => onSelectPreview(dataset)}
                className="px-3 py-1.5 rounded-lg bg-cyan-600/80 hover:bg-cyan-500 text-white font-semibold shadow-md shadow-cyan-600/30 transition-all"
              >
                Inspect & Preview
              </button>
            </>
          ) : (
            <span className="px-3 py-1.5 rounded-lg bg-slate-900 text-slate-500 font-semibold border border-slate-800">
              Queued
            </span>
          )}
        </div>
      </div>
    </div>
  );
};
