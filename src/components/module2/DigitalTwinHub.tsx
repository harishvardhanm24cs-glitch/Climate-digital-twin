import React, { useState } from 'react';
import { ClimateStateDashboard } from './ClimateStateDashboard';
import { SpatialClimateGrid } from './SpatialClimateGrid';
import { SynchronizationDashboard } from './SynchronizationDashboard';
import { HistoricalTimeline } from './HistoricalTimeline';
import { TwinQueryDashboard } from './TwinQueryDashboard';
import { TwinHealthMonitor } from './TwinHealthMonitor';

type SubTab = 'state-engine' | 'spatial-grid' | 'sync' | 'timeline' | 'query' | 'health';

export const DigitalTwinHub: React.FC = () => {
  const [activeSubTab, setActiveSubTab] = useState<SubTab>('state-engine');

  const tabs = [
    { id: 'state-engine' as SubTab, name: '🌡️ Phase 2.1: Climate State Engine' },
    { id: 'spatial-grid' as SubTab, name: '🗺️ Phase 2.2: Spatial Climate Grid' },
    { id: 'sync' as SubTab, name: '🔄 Phase 2.3: State Synchronization' },
    { id: 'timeline' as SubTab, name: '🕐 Phase 2.4: Historical Timeline' },
    { id: 'query' as SubTab, name: '🔮 Phase 2.5: Twin Query Engine' },
    { id: 'health' as SubTab, name: '🏥 Phase 2.6: Twin Health Monitor' },
  ];

  return (
    <div className="min-h-screen bg-[#08111F] text-slate-100 p-6 font-sans antialiased">
      {/* HUD Page Header */}
      <header className="mb-6 flex flex-col md:flex-row md:items-center justify-between border-b border-slate-800 pb-5 gap-4">
        <div>
          <div className="flex items-center gap-3 mb-1">
            <span className="px-2.5 py-1 rounded bg-indigo-500/10 text-indigo-400 border border-indigo-500/30 text-xs font-bold uppercase tracking-widest">
              Module 2
            </span>
            <span className="text-xs text-slate-400">Climate Digital Twin Platform</span>
          </div>
          <h1 className="text-2xl md:text-3xl font-extrabold tracking-tight text-slate-100">
            Tamil Nadu Climate Digital Twin
          </h1>
          <p className="text-xs text-slate-400 mt-0.5">
            Living representation of climate observations · 0.25° Spatial Mesh Grid · Real-time delta updates
          </p>
        </div>
      </header>

      {/* Sub-navigation Tabs */}
      <div className="flex flex-wrap items-center gap-2 mb-6 bg-[#111C2D] p-2 rounded-xl border border-slate-800">
        {tabs.map((tab) => (
          <button
            key={tab.id}
            onClick={() => setActiveSubTab(tab.id)}
            className={`px-4 py-2 rounded-lg text-xs font-bold transition-all ${
              activeSubTab === tab.id
                ? 'bg-indigo-600 text-white shadow-lg shadow-indigo-600/30'
                : 'text-slate-400 hover:text-slate-200'
            }`}
          >
            {tab.name}
          </button>
        ))}
      </div>

      {/* Conditional Rendering of Dashboards */}
      <div className="space-y-4">
        {activeSubTab === 'state-engine' && <ClimateStateDashboard />}
        {activeSubTab === 'spatial-grid' && <SpatialClimateGrid />}
        {activeSubTab === 'sync' && <SynchronizationDashboard />}
        {activeSubTab === 'timeline' && <HistoricalTimeline />}
        {activeSubTab === 'query' && <TwinQueryDashboard />}
        {activeSubTab === 'health' && <TwinHealthMonitor />}
      </div>
    </div>
  );
};

export default DigitalTwinHub;

