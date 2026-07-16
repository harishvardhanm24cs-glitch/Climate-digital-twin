import React from 'react';
import { TwinStatusCard } from './TwinStatusCard';
import { StateSummary } from './StateSummary';

const GridStateTable: React.FC = () => {
  const grids = [
    { id: 'TN_00425', date: '2026-06-28', rain: 21.4, maxT: 34.2, minT: 25.0, version: 'v1.0.0', status: 'CURRENT' },
    { id: 'IN_GRID_1300_8025', date: '2026-06-28', rain: 14.5, maxT: 34.2, minT: 24.1, version: 'v1.0.0', status: 'CURRENT' },
    { id: 'IN_GRID_1300_8050', date: '2026-06-28', rain: 45.0, maxT: 38.5, minT: 26.0, version: 'v1.0.1', status: 'CURRENT' },
    { id: 'IN_GRID_1325_8025', date: '2026-06-28', rain: 2.5, maxT: 33.8, minT: 23.5, version: 'v1.0.0', status: 'CURRENT' },
  ];

  return (
    <div className="bg-[#111C2D] rounded-xl border border-slate-800 p-5 shadow-xl">
      <h3 className="text-md font-bold text-slate-100 mb-4">Active Grid Cell State Registry</h3>
      <div className="overflow-x-auto">
        <table className="w-full text-left text-xs text-slate-300">
          <thead className="bg-[#08111F] text-slate-400 font-semibold border-b border-slate-800">
            <tr>
              <th className="p-2.5">Grid ID</th>
              <th className="p-2.5">Date</th>
              <th className="p-2.5">Rainfall (mm)</th>
              <th className="p-2.5">Max Temp (°C)</th>
              <th className="p-2.5">Min Temp (°C)</th>
              <th className="p-2.5">Version</th>
              <th className="p-2.5">Status</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-800/60">
            {grids.map((g) => (
              <tr key={g.id} className="hover:bg-[#16253A]/40 font-mono">
                <td className="p-2.5 text-cyan-400 font-bold">{g.id}</td>
                <td className="p-2.5 text-slate-400">{g.date}</td>
                <td className="p-2.5 text-blue-400">{g.rain}</td>
                <td className="p-2.5 text-orange-400">{g.maxT}</td>
                <td className="p-2.5 text-sky-400">{g.minT}</td>
                <td className="p-2.5 text-indigo-400">{g.version}</td>
                <td className="p-2.5">
                  <span className="px-2 py-0.5 bg-emerald-950 text-emerald-400 border border-emerald-800 rounded text-xs font-bold">
                    {g.status}
                  </span>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
};

export const ClimateStateDashboard: React.FC = () => {
  return (
    <div className="min-h-screen bg-[#08111F] text-slate-100 p-6 font-sans antialiased">
      {/* Header */}
      <header className="mb-6 flex flex-col md:flex-row md:items-center justify-between border-b border-slate-800 pb-5">
        <div>
          <div className="flex items-center space-x-3">
            <span className="px-2.5 py-1 rounded bg-cyan-500/10 text-cyan-400 border border-cyan-500/30 text-xs font-bold uppercase tracking-widest">
              Module 2 - Phase 2.1
            </span>
            <span className="text-xs text-slate-400">Climate Digital Twin • State Engine</span>
          </div>
          <h1 className="text-2xl md:text-3xl font-extrabold tracking-tight mt-1 text-slate-100">
            Climate Twin State Overview
          </h1>
          <p className="text-xs text-slate-400 mt-0.5">
            In-Memory Cached Virtual Climate State Representation (Tamil Nadu & All-India Grid Mesh)
          </p>
        </div>
        <div className="mt-4 md:mt-0 flex items-center space-x-3">
          <span className="inline-flex items-center px-3 py-1.5 rounded-lg bg-emerald-950/80 border border-emerald-800/60 text-emerald-400 text-xs font-semibold">
            <span className="w-2 h-2 rounded-full bg-emerald-400 mr-2 animate-pulse" />
            Living Digital Twin Active
          </span>
        </div>
      </header>

      {/* Twin Status Cards */}
      <TwinStatusCard />

      {/* Active State Summary */}
      <StateSummary />

      {/* Grid State Table */}
      <GridStateTable />
    </div>
  );
};

export default ClimateStateDashboard;
