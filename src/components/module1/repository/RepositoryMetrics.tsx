import React from 'react';

export const RepositoryMetrics: React.FC = () => {
  return (
    <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-6">
      <div className="bg-[#111C2D] border border-slate-800 rounded-xl p-4 shadow-lg">
        <span className="text-xs font-medium text-slate-400">Total Climate Observations</span>
        <div className="text-2xl font-bold text-slate-100 mt-1">3,246,231</div>
        <span className="text-xs text-emerald-400 mt-1 block">✓ GiST Spatial Indexed</span>
      </div>
      <div className="bg-[#111C2D] border border-slate-800 rounded-xl p-4 shadow-lg">
        <span className="text-xs font-medium text-slate-400">Registered Master Datasets</span>
        <div className="text-2xl font-bold text-cyan-400 mt-1">3 Datasets</div>
        <span className="text-xs text-slate-400 mt-1 block">IMD Rain • MaxT • MinT</span>
      </div>
      <div className="bg-[#111C2D] border border-slate-800 rounded-xl p-4 shadow-lg">
        <span className="text-xs font-medium text-slate-400">PostGIS Storage Volume</span>
        <div className="text-2xl font-bold text-emerald-400 mt-1">2.8 GB</div>
        <span className="text-xs text-slate-400 mt-1 block">Geometry(Point, 4326)</span>
      </div>
      <div className="bg-[#111C2D] border border-slate-800 rounded-xl p-4 shadow-lg">
        <span className="text-xs font-medium text-slate-400">Repository Operational Health</span>
        <div className="text-2xl font-bold text-indigo-400 mt-1">Healthy</div>
        <span className="text-xs text-emerald-400 mt-1 block">Internal APIs Active</span>
      </div>
    </div>
  );
};
