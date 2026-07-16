import React from 'react';

export const StatisticsPanel: React.FC = () => {
  return (
    <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-6">
      <div className="bg-[#111C2D] border border-slate-800 rounded-xl p-4 shadow-lg">
        <span className="text-xs font-medium text-slate-400">Total Observations Acquired</span>
        <div className="text-2xl font-bold text-slate-100 mt-1">4.80 Million</div>
        <span className="text-xs text-emerald-400 mt-1 block">✓ 100% Integrity Checksum</span>
      </div>
      <div className="bg-[#111C2D] border border-slate-800 rounded-xl p-4 shadow-lg">
        <span className="text-xs font-medium text-slate-400">Acquired Storage Volume</span>
        <div className="text-2xl font-bold text-cyan-400 mt-1">4.33 GB</div>
        <span className="text-xs text-slate-400 mt-1 block">NetCDF / GRD Archives</span>
      </div>
      <div className="bg-[#111C2D] border border-slate-800 rounded-xl p-4 shadow-lg">
        <span className="text-xs font-medium text-slate-400">Active Dataset Feeds</span>
        <div className="text-2xl font-bold text-emerald-400 mt-1">3 Imported</div>
        <span className="text-xs text-slate-400 mt-1 block">2 Queued / Waiting</span>
      </div>
      <div className="bg-[#111C2D] border border-slate-800 rounded-xl p-4 shadow-lg">
        <span className="text-xs font-medium text-slate-400">Spatial Grid Resolution</span>
        <div className="text-2xl font-bold text-indigo-400 mt-1">0.25° x 0.25°</div>
        <span className="text-xs text-slate-400 mt-1 block">WGS84 EPSG:4326</span>
      </div>
    </div>
  );
};
