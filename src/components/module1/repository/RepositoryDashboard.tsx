import React from 'react';
import { RepositoryMetrics } from './RepositoryMetrics';
import { QueryExplorer } from './QueryExplorer';
import { LineageViewer } from './LineageViewer';

export const RepositoryDashboard: React.FC = () => {
  return (
    <div className="min-h-screen bg-[#08111F] text-slate-100 p-6 font-sans antialiased">
      {/* Header */}
      <header className="mb-6 flex flex-col md:flex-row md:items-center justify-between border-b border-slate-800 pb-5">
        <div>
          <div className="flex items-center space-x-3">
            <span className="px-2.5 py-1 rounded bg-cyan-500/10 text-cyan-400 border border-cyan-500/30 text-xs font-bold uppercase tracking-widest">
              Module 1 - Phase 1.5
            </span>
            <span className="text-xs text-slate-400">National Climate Repository System</span>
          </div>
          <h1 className="text-2xl md:text-3xl font-extrabold tracking-tight mt-1 text-slate-100">
            Repository Monitoring Center
          </h1>
          <p className="text-xs text-slate-400 mt-0.5">
            PostgreSQL / PostGIS Spatial Persistence & Internal Service APIs (Geometry Point 4326 • GiST Index)
          </p>
        </div>
        <div className="mt-4 md:mt-0 flex items-center space-x-3">
          <span className="inline-flex items-center px-3 py-1.5 rounded-lg bg-emerald-950/80 border border-emerald-800/60 text-emerald-400 text-xs font-semibold">
            <span className="w-2 h-2 rounded-full bg-emerald-400 mr-2 animate-pulse" /> PostGIS Repository Healthy
          </span>
        </div>
      </header>

      {/* Metrics */}
      <RepositoryMetrics />

      {/* Grid Layout */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2">
          <QueryExplorer />
        </div>
        <div>
          <LineageViewer />
        </div>
      </div>
    </div>
  );
};

export default RepositoryDashboard;
