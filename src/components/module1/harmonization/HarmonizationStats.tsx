import React from 'react';

export const HarmonizationStats: React.FC = () => {
  return (
    <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-6">
      <div className="bg-[#111C2D] border border-slate-800 rounded-xl p-4 shadow-lg">
        <span className="text-xs font-medium text-slate-400">Total Input Records</span>
        <div className="text-2xl font-bold text-slate-100 mt-1">4.80 Million</div>
        <span className="text-xs text-slate-400 mt-1 block">NetCDF & GRD Packages</span>
      </div>
      <div className="bg-[#111C2D] border border-slate-800 rounded-xl p-4 shadow-lg">
        <span className="text-xs font-medium text-slate-400">Harmonized Merged Records</span>
        <div className="text-2xl font-bold text-emerald-400 mt-1">4.80 Million</div>
        <span className="text-xs text-emerald-400 mt-1 block">✓ 100% Unification Rate</span>
      </div>
      <div className="bg-[#111C2D] border border-slate-800 rounded-xl p-4 shadow-lg">
        <span className="text-xs font-medium text-slate-400">Rejected Records</span>
        <div className="text-2xl font-bold text-cyan-400 mt-1">0 Records</div>
        <span className="text-xs text-slate-400 mt-1 block">Zero Schema Anomalies</span>
      </div>
      <div className="bg-[#111C2D] border border-slate-800 rounded-xl p-4 shadow-lg">
        <span className="text-xs font-medium text-slate-400">Export Deliverables</span>
        <div className="text-2xl font-bold text-indigo-400 mt-1">Parquet & CSV</div>
        <span className="text-xs text-slate-400 mt-1 block">climate_master binaries</span>
      </div>
    </div>
  );
};
