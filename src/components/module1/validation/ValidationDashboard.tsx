import React, { useState } from 'react';
import { ValidationCard, ValidationDatasetItem } from './ValidationCard';
import { DatasetHealth } from './DatasetHealth';
import { ErrorInspector, RecommendationPanel } from './ErrorInspector';

export const ValidationDashboard: React.FC = () => {
  const [selectedDs, setSelectedDs] = useState<ValidationDatasetItem | null>(null);

  const mockValidations: ValidationDatasetItem[] = [
    {
      id: 'DS_IMD_RAIN',
      name: 'IMD Daily Rainfall Grids',
      source: 'IMD Rainfall',
      scorePct: 98.4,
      gateStatus: 'PASS',
      integrity: 100,
      structure: 98,
      temporal: 95,
      spatial: 99,
      climate: 98.4,
      metadata: 100
    },
    {
      id: 'DS_IMD_MAXT',
      name: 'IMD Maximum Temperature Grids',
      source: 'IMD Maximum Temperature',
      scorePct: 98.0,
      gateStatus: 'PASS',
      integrity: 100,
      structure: 98,
      temporal: 96,
      spatial: 98,
      climate: 98.0,
      metadata: 100
    },
    {
      id: 'DS_IMD_MINT',
      name: 'IMD Minimum Temperature Grids',
      source: 'IMD Minimum Temperature',
      scorePct: 97.5,
      gateStatus: 'PASS',
      integrity: 100,
      structure: 98,
      temporal: 94,
      spatial: 98,
      climate: 97.5,
      metadata: 100
    }
  ];

  return (
    <div className="min-h-screen bg-[#08111F] text-slate-100 p-6 font-sans antialiased">
      {/* QA Header */}
      <header className="mb-6 flex flex-col md:flex-row md:items-center justify-between border-b border-slate-800 pb-5">
        <div>
          <div className="flex items-center space-x-3">
            <span className="px-2.5 py-1 rounded bg-cyan-500/10 text-cyan-400 border border-cyan-500/30 text-xs font-bold uppercase tracking-widest">
              Module 1 - Phase 1.3
            </span>
            <span className="text-xs text-slate-400">Scientific QA Validation Gate</span>
          </div>
          <h1 className="text-2xl md:text-3xl font-extrabold tracking-tight mt-1 text-slate-100">
            National Climate Dataset Validation Control Center
          </h1>
          <p className="text-xs text-slate-400 mt-0.5">
            6-Layer Read-Only Scientific Quality Assurance Gate (PASS / FAIL Evaluation)
          </p>
        </div>
        <div className="mt-4 md:mt-0 flex items-center space-x-3">
          <span className="inline-flex items-center px-3 py-1.5 rounded-lg bg-emerald-950/80 border border-emerald-800/60 text-emerald-400 text-xs font-semibold">
            <span className="w-2 h-2 rounded-full bg-emerald-400 mr-2 animate-pulse" /> Overall Quality Gate: PASS (98.0% Avg)
          </span>
        </div>
      </header>

      {/* Main Grid Layout */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 mb-6">
        {/* Left 2 Columns: Validation Cards */}
        <div className="lg:col-span-2 space-y-4">
          <div className="flex items-center justify-between mb-2">
            <h2 className="text-md font-bold text-slate-200 tracking-wide">Evaluated Dataset QA Cards</h2>
            <span className="text-xs text-slate-400">Showing 3 Validated Feeds</span>
          </div>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            {mockValidations.map((ds) => (
              <ValidationCard 
                key={ds.id} 
                dataset={ds} 
                onSelectDetails={(selected) => setSelectedDs(selected)} 
              />
            ))}
          </div>
          <ErrorInspector />
        </div>

        {/* Right Column: Health Breakdown & Recommendations */}
        <div className="space-y-6">
          <DatasetHealth />
          <RecommendationPanel />
        </div>
      </div>
    </div>
  );
};

export default ValidationDashboard;
