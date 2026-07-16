import React from 'react';

export const CoverageMap: React.FC = () => {
  return (
    <div className="bg-[#111C2D] rounded-xl border border-slate-800 p-5 shadow-xl relative overflow-hidden">
      <div className="flex items-center justify-between mb-4">
        <div>
          <h3 className="text-md font-bold text-slate-100">National Dataset Spatial Coverage</h3>
          <p className="text-xs text-slate-400">All-India Grid Mesh (0.25° x 0.25°) with Tamil Nadu Focal Zone</p>
        </div>
        <div className="flex items-center space-x-3 text-xs">
          <span className="flex items-center space-x-1.5"><span className="w-2.5 h-2.5 rounded-full bg-cyan-400 inline-block" /> <span className="text-slate-300">IMD Gridded</span></span>
          <span className="flex items-center space-x-1.5"><span className="w-2.5 h-2.5 rounded-full bg-emerald-400 inline-block" /> <span className="text-slate-300">INSAT Telemetry</span></span>
          <span className="flex items-center space-x-1.5"><span className="w-2.5 h-2.5 rounded-full bg-amber-400 inline-block" /> <span className="text-slate-300">MOSDAC SST</span></span>
        </div>
      </div>

      {/* Spatial Mesh Map Visualizer Box */}
      <div className="h-64 rounded-lg bg-[#08111F] border border-slate-800 relative flex items-center justify-center p-4">
        <div className="absolute inset-0 bg-[radial-gradient(#1e293b_1px,transparent_1px)] [background-size:16px_16px] opacity-40" />
        <div className="relative text-center z-10">
          <div className="w-16 h-16 mx-auto mb-3 rounded-full bg-cyan-500/10 border border-cyan-500/30 flex items-center justify-center text-cyan-400 font-bold text-xl shadow-lg shadow-cyan-500/10 animate-pulse">
            🇮🇳
          </div>
          <p className="text-sm font-semibold text-slate-200">National Earth Observation Grid Mesh Active</p>
          <p className="text-xs text-slate-400 max-w-md mt-1">1,420 Active Grid Cells synched across Indian subcontinent coordinates (8°N - 37°N, 68°E - 97°E)</p>
        </div>
      </div>
    </div>
  );
};
