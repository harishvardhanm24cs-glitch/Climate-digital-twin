import React from 'react';

export const TwinStatusCard: React.FC = () => {
  return (
    <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-6">
      <div className="bg-[#111C2D] border border-slate-800 rounded-xl p-4 shadow-lg">
        <span className="text-xs font-medium text-slate-400">Digital Twin Operational Status</span>
        <div className="text-2xl font-bold text-emerald-400 mt-1">🟢 Living Twin Active</div>
        <span className="text-xs text-slate-400 mt-1 block">In-Memory Cached State</span>
      </div>
      <div className="bg-[#111C2D] border border-slate-800 rounded-xl p-4 shadow-lg">
        <span className="text-xs font-medium text-slate-400">Active State Version</span>
        <div className="text-2xl font-bold text-cyan-400 mt-1">v2.1.0</div>
        <span className="text-xs text-slate-400 mt-1 block">Semantic Delta Tracking</span>
      </div>
      <div className="bg-[#111C2D] border border-slate-800 rounded-xl p-4 shadow-lg">
        <span className="text-xs font-medium text-slate-400">Total Climate Grid Cells</span>
        <div className="text-2xl font-bold text-slate-100 mt-1">1,420 Grid Cells</div>
        <span className="text-xs text-emerald-400 mt-1 block">Tamil Nadu & All-India</span>
      </div>
      <div className="bg-[#111C2D] border border-slate-800 rounded-xl p-4 shadow-lg">
        <span className="text-xs font-medium text-slate-400">State Synchronization</span>
        <div className="text-2xl font-bold text-indigo-400 mt-1">Real-Time</div>
        <span className="text-xs text-slate-400 mt-1 block">Last sync: Just now</span>
      </div>
    </div>
  );
};
