import React from 'react';
import { AcquisitionDataset } from './DatasetCard';

interface PreviewProps {
  dataset: AcquisitionDataset | null;
}

export const DatasetPreview: React.FC<PreviewProps> = ({ dataset }) => {
  if (!dataset) {
    return (
      <div className="bg-[#111C2D] rounded-xl border border-slate-800 p-8 text-center text-slate-400">
        <p className="text-sm font-semibold">Select a dataset card to inspect variables and dimensional preview matrices.</p>
      </div>
    );
  }

  return (
    <div className="bg-[#111C2D] rounded-xl border border-slate-800 p-5 shadow-xl">
      <div className="flex items-center justify-between mb-4 border-b border-slate-800 pb-3">
        <div>
          <h3 className="text-md font-bold text-slate-100">{dataset.name}</h3>
          <span className="text-xs text-cyan-400 font-mono">Format: {dataset.fileType} • CRS: EPSG:4326</span>
        </div>
        <span className="px-3 py-1 bg-emerald-950 text-emerald-400 border border-emerald-800 rounded-lg text-xs font-semibold">
          Structure Verified
        </span>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-4 text-xs">
        <div className="bg-[#08111F] p-3.5 rounded-lg border border-slate-800">
          <span className="text-slate-400 font-medium block mb-2">Multidimensional Tensor Shape</span>
          <div className="text-lg font-mono font-bold text-slate-100">{dataset.dimensionsSummary}</div>
          <p className="text-slate-500 mt-1">365 Daily Slices across 0.25° x 0.25° All-India Grid</p>
        </div>
        <div className="bg-[#08111F] p-3.5 rounded-lg border border-slate-800">
          <span className="text-slate-400 font-medium block mb-2">Detected Climate Variables</span>
          <div className="flex flex-wrap gap-1.5">
            <span className="px-2 py-1 bg-cyan-950 text-cyan-300 rounded border border-cyan-800">rain (mm)</span>
            <span className="px-2 py-1 bg-slate-800 text-slate-300 rounded">latitude</span>
            <span className="px-2 py-1 bg-slate-800 text-slate-300 rounded">longitude</span>
            <span className="px-2 py-1 bg-slate-800 text-slate-300 rounded">time</span>
          </div>
        </div>
      </div>

      <div>
        <span className="text-xs font-semibold text-slate-400 block mb-2">Sample Matrix Grid Slice (Time T=0)</span>
        <div className="bg-[#08111F] p-3 rounded-lg border border-slate-800 font-mono text-xs text-slate-300 overflow-x-auto">
          <div className="grid grid-cols-4 gap-2 text-center">
            <div className="bg-slate-900 p-2 rounded">0.0 mm</div>
            <div className="bg-slate-900 p-2 rounded text-cyan-400">14.2 mm</div>
            <div className="bg-slate-900 p-2 rounded text-cyan-400">28.5 mm</div>
            <div className="bg-slate-900 p-2 rounded">0.0 mm</div>
          </div>
        </div>
      </div>
    </div>
  );
};
