import React from 'react';
import { PipelineProgress } from './PipelineProgress';
import { CanonicalSchemaViewer } from './CanonicalSchemaViewer';
import { HarmonizationStats } from './HarmonizationStats';

export const HarmonizationDashboard: React.FC = () => {
  return (
    <div className="min-h-screen bg-[#08111F] text-slate-100 p-6 font-sans antialiased">
      {/* Header */}
      <header className="mb-6 flex flex-col md:flex-row md:items-center justify-between border-b border-slate-800 pb-5">
        <div>
          <div className="flex items-center space-x-3">
            <span className="px-2.5 py-1 rounded bg-cyan-500/10 text-cyan-400 border border-cyan-500/30 text-xs font-bold uppercase tracking-widest">
              Module 1 - Phase 1.4
            </span>
            <span className="text-xs text-slate-400">Climate Dataset Harmonization Center</span>
          </div>
          <h1 className="text-2xl md:text-3xl font-extrabold tracking-tight mt-1 text-slate-100">
            Climate Master Dataset Processing Center
          </h1>
          <p className="text-xs text-slate-400 mt-0.5">
            Heterogeneous Data Unification (Variables • Units • Coordinates • ISO Timestamps)
          </p>
        </div>
        <div className="mt-4 md:mt-0 flex items-center space-x-3">
          <span className="inline-flex items-center px-3 py-1.5 rounded-lg bg-emerald-950/80 border border-emerald-800/60 text-emerald-400 text-xs font-semibold">
            <span className="w-2 h-2 rounded-full bg-emerald-400 mr-2 animate-pulse" /> Climate Master Dataset Ready (v1.4.0)
          </span>
        </div>
      </header>

      {/* Stats */}
      <HarmonizationStats />

      {/* Visual Pipeline Flow */}
      <PipelineProgress />

      {/* Schema Inspector */}
      <CanonicalSchemaViewer />
    </div>
  );
};

export default HarmonizationDashboard;
