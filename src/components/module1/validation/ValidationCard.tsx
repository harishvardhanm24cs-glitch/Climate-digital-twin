import React from 'react';
import { ValidationScore } from './ValidationScore';

export interface ValidationDatasetItem {
  id: string;
  name: string;
  source: string;
  scorePct: number;
  gateStatus: 'PASS' | 'FAIL';
  integrity: number;
  structure: number;
  temporal: number;
  spatial: number;
  climate: number;
  metadata: number;
}

interface ValidationCardProps {
  dataset: ValidationDatasetItem;
  onSelectDetails: (ds: ValidationDatasetItem) => void;
}

export const ValidationCard: React.FC<ValidationCardProps> = ({ dataset, onSelectDetails }) => {
  return (
    <div className="bg-[#16253A]/80 border border-slate-700/60 rounded-xl p-5 shadow-xl backdrop-blur-md">
      <div className="flex items-center justify-between mb-3">
        <span className="text-xs font-semibold text-cyan-400 uppercase tracking-wider">{dataset.source}</span>
        <ValidationScore scorePct={dataset.scorePct} gateStatus={dataset.gateStatus} />
      </div>

      <h3 className="text-md font-bold text-slate-100 mb-4">{dataset.name}</h3>

      <div className="space-y-2 mb-4 text-xs">
        <div className="flex justify-between text-slate-300">
          <span>✔ Integrity Validation</span>
          <span className="font-mono text-emerald-400 font-bold">{dataset.integrity}%</span>
        </div>
        <div className="flex justify-between text-slate-300">
          <span>✔ Structural Validation</span>
          <span className="font-mono text-emerald-400 font-bold">{dataset.structure}%</span>
        </div>
        <div className="flex justify-between text-slate-300">
          <span>⚠ Temporal Validation</span>
          <span className="font-mono text-amber-400 font-bold">{dataset.temporal}%</span>
        </div>
        <div className="flex justify-between text-slate-300">
          <span>✔ Spatial Grid Validation</span>
          <span className="font-mono text-emerald-400 font-bold">{dataset.spatial}%</span>
        </div>
      </div>

      <div className="pt-3 border-t border-slate-800 flex justify-end">
        <button
          onClick={() => onSelectDetails(dataset)}
          className="px-3 py-1.5 rounded-lg bg-cyan-600/80 hover:bg-cyan-500 text-white font-semibold text-xs shadow-md shadow-cyan-600/30 transition-all"
        >
          Inspect QA Layers
        </button>
      </div>
    </div>
  );
};
