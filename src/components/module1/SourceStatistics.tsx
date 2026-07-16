import React from 'react';

export const SourceStatistics: React.FC = () => {
  return (
    <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-6">
      <div className="bg-[#111C2D] border border-slate-800 rounded-xl p-4 shadow-lg">
        <span className="text-xs font-medium text-slate-400">Total Registered Sources</span>
        <div className="text-2xl font-bold text-slate-100 mt-1">5 National Feeds</div>
        <span className="text-xs text-cyan-400 mt-1 block">3 Active Streams</span>
      </div>
      <div className="bg-[#111C2D] border border-slate-800 rounded-xl p-4 shadow-lg">
        <span className="text-xs font-medium text-slate-400">Total Archive Files</span>
        <div className="text-2xl font-bold text-emerald-400 mt-1">2,720 Files</div>
        <span className="text-xs text-slate-400 mt-1 block">NetCDF / HDF5 / Scatsat</span>
      </div>
      <div className="bg-[#111C2D] border border-slate-800 rounded-xl p-4 shadow-lg">
        <span className="text-xs font-medium text-slate-400">Endpoint Health Score</span>
        <div className="text-2xl font-bold text-cyan-400 mt-1">100% Passed</div>
        <span className="text-xs text-emerald-400 mt-1 block">Latency &lt; 20ms</span>
      </div>
      <div className="bg-[#111C2D] border border-slate-800 rounded-xl p-4 shadow-lg">
        <span className="text-xs font-medium text-slate-400">National Grid Mesh</span>
        <div className="text-2xl font-bold text-indigo-400 mt-1">0.25° x 0.25°</div>
        <span className="text-xs text-slate-400 mt-1 block">All-India Coverage</span>
      </div>
    </div>
  );
};
