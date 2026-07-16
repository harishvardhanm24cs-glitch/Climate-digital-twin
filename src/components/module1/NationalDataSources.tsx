import React, { useState } from 'react';
import { SourceCard, SourceData } from './SourceCard';
import { SourceStatistics } from './SourceStatistics';
import { CoverageMap } from './CoverageMap';
import { ActivityTimeline } from './ActivityTimeline';
import { DatasetAcquisition } from './acquisition/DatasetAcquisition';
import { ValidationDashboard } from './validation/ValidationDashboard';
import { HarmonizationDashboard } from './harmonization/HarmonizationDashboard';
import { RepositoryDashboard } from './repository/RepositoryDashboard';

export const NationalDataSources: React.FC = () => {
  const [subTab, setSubTab] = useState<'sources' | 'acquisition' | 'validation' | 'harmonization' | 'repository'>('sources');
  const [selectedSourceKey, setSelectedSourceKey] = useState<string | null>(null);

  const mockSources: SourceData[] = [
    {
      key: 'IMD',
      name: 'India Meteorological Department (IMD)',
      type: 'Gridded Precipitation & Temperature',
      resolution: '0.25° x 0.25° Mesh Grid',
      coverage: 'All India & Coastal Waters',
      status: 'CONNECTED',
      fileCount: 1420,
      lastUpdated: 'Today, 10:45 AM',
      enabled: true
    },
    {
      key: 'INSAT',
      name: 'INSAT-3D/3DR Earth Observation Satellites',
      type: 'Multi-Spectral Satellite Telemetry',
      resolution: '1 km Thermal / 4 km Infrared',
      coverage: 'Indian Ocean Region & Subcontinent',
      status: 'CONNECTED',
      fileCount: 890,
      lastUpdated: 'Today, 11:30 AM',
      enabled: true
    },
    {
      key: 'MOSDAC',
      name: 'Meteorological & Oceanographic Satellite Data Archival Centre',
      type: 'Sea Surface Temperature & Ocean Winds',
      resolution: '0.1° Oceanic Grid',
      coverage: 'Indian Ocean & Arabian Sea',
      status: 'WAITING',
      fileCount: 410,
      lastUpdated: 'Yesterday, 08:15 PM',
      enabled: true
    },
    {
      key: 'Bhuvan',
      name: 'ISRO Bhuvan Geo-Spatial Platform',
      type: 'LULC, Geomorphology & Soil Texture',
      resolution: 'Vector & 30m Raster',
      coverage: 'National Boundaries',
      status: 'NOT_CONFIGURED',
      fileCount: 0,
      lastUpdated: 'N/A',
      enabled: false
    },
    {
      key: 'NICES',
      name: 'National Information System for Climate & Environment Studies',
      type: 'Essential Climate Variables (ECVs)',
      resolution: 'Variable Spatial Products',
      coverage: 'South Asia',
      status: 'FUTURE_INTEGRATION',
      fileCount: 0,
      lastUpdated: 'N/A',
      enabled: false
    }
  ];

  return (
    <div className="min-h-screen bg-[#08111F] text-slate-100 p-6 font-sans antialiased">
      {/* Module 1 Sub-Navigation Bar */}
      <div className="flex items-center space-x-3 mb-6 bg-[#111C2D] p-2 rounded-xl border border-slate-800">
        <button
          onClick={() => setSubTab('sources')}
          className={`px-4 py-2 rounded-lg text-xs font-bold transition-all ${
            subTab === 'sources' 
              ? 'bg-cyan-600 text-white shadow-lg shadow-cyan-600/30' 
              : 'text-slate-400 hover:text-slate-200'
          }`}
        >
          🛰️ Phase 1.1: Data Source Manager
        </button>
        <button
          onClick={() => setSubTab('acquisition')}
          className={`px-4 py-2 rounded-lg text-xs font-bold transition-all ${
            subTab === 'acquisition' 
              ? 'bg-cyan-600 text-white shadow-lg shadow-cyan-600/30' 
              : 'text-slate-400 hover:text-slate-200'
          }`}
        >
          📦 Phase 1.2: Dataset Acquisition System
        </button>
        <button
          onClick={() => setSubTab('validation')}
          className={`px-4 py-2 rounded-lg text-xs font-bold transition-all ${
            subTab === 'validation' 
              ? 'bg-cyan-600 text-white shadow-lg shadow-cyan-600/30' 
              : 'text-slate-400 hover:text-slate-200'
          }`}
        >
          🛡️ Phase 1.3: Dataset Validation System
        </button>
        <button
          onClick={() => setSubTab('harmonization')}
          className={`px-4 py-2 rounded-lg text-xs font-bold transition-all ${
            subTab === 'harmonization' 
              ? 'bg-cyan-600 text-white shadow-lg shadow-cyan-600/30' 
              : 'text-slate-400 hover:text-slate-200'
          }`}
        >
          ⚙️ Phase 1.4: Climate Dataset Harmonization
        </button>
        <button
          onClick={() => setSubTab('repository')}
          className={`px-4 py-2 rounded-lg text-xs font-bold transition-all ${
            subTab === 'repository' 
              ? 'bg-cyan-600 text-white shadow-lg shadow-cyan-600/30' 
              : 'text-slate-400 hover:text-slate-200'
          }`}
        >
          🗄️ Phase 1.5: National Climate Repository
        </button>
      </div>

      {subTab === 'repository' ? (
        <RepositoryDashboard />
      ) : subTab === 'harmonization' ? (
        <HarmonizationDashboard />
      ) : subTab === 'validation' ? (
        <ValidationDashboard />
      ) : subTab === 'acquisition' ? (
        <DatasetAcquisition />
      ) : (
        <>
          {/* Control Room Header */}
          <header className="mb-6 flex flex-col md:flex-row md:items-center justify-between border-b border-slate-800 pb-5">
            <div>
              <div className="flex items-center space-x-3">
                <span className="px-2.5 py-1 rounded bg-cyan-500/10 text-cyan-400 border border-cyan-500/30 text-xs font-bold uppercase tracking-widest">
                  Module 1 - Phase 1.1
                </span>
                <span className="text-xs text-slate-400">ISRO Climate Twin Integration</span>
              </div>
              <h1 className="text-2xl md:text-3xl font-extrabold tracking-tight mt-1 text-slate-100">
                National Climate Data Source Manager
              </h1>
              <p className="text-xs text-slate-400 mt-0.5">
                Official Indian Earth Observation Control Center (IMD • INSAT • MOSDAC • Bhuvan)
              </p>
            </div>
            <div className="mt-4 md:mt-0 flex items-center space-x-3">
              <span className="inline-flex items-center px-3 py-1.5 rounded-lg bg-emerald-950/80 border border-emerald-800/60 text-emerald-400 text-xs font-semibold">
                <span className="w-2 h-2 rounded-full bg-emerald-400 mr-2 animate-pulse" /> Mission Control Ready
              </span>
            </div>
          </header>

      {/* High Level Platform Health Statistics */}
      <SourceStatistics />

      {/* Main Grid Layout: Source Cards & Spatial Sidebar */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 mb-6">
        {/* Left 2 Columns: Data Source Cards */}
        <div className="lg:col-span-2 space-y-4">
          <div className="flex items-center justify-between mb-2">
            <h2 className="text-md font-bold text-slate-200 tracking-wide">Registered Data Feeds</h2>
            <span className="text-xs text-slate-400">Showing 5 Registered Feeds</span>
          </div>
          <div className="space-y-4">
            {mockSources.map((source) => (
              <SourceCard 
                key={source.key} 
                source={source} 
                onSelectDetails={(key) => setSelectedSourceKey(key)} 
              />
            ))}
          </div>
        </div>

        {/* Right Column: Spatial Coverage Map & Activity Feed */}
        <div className="space-y-6">
          <CoverageMap />
          <ActivityTimeline />
        </div>
      </div>

      {/* Source Details Modal */}
      {selectedSourceKey && (
        <div className="fixed inset-0 bg-black/70 backdrop-blur-sm flex items-center justify-center p-4 z-50">
          <div className="bg-[#111C2D] border border-slate-700 rounded-2xl max-w-lg w-full p-6 shadow-2xl relative">
            <h3 className="text-lg font-bold text-slate-100 mb-2">
              Source Metadata Details: {selectedSourceKey}
            </h3>
            <p className="text-xs text-slate-400 mb-4">
              Official data stream telemetry and archival registry details.
            </p>
            <div className="bg-[#08111F] p-4 rounded-xl border border-slate-800 text-xs space-y-2 text-slate-300">
              <div><span className="text-slate-500">Source Key:</span> {selectedSourceKey}</div>
              <div><span className="text-slate-500">API Protocol:</span> HTTPS REST / OGC WMS</div>
              <div><span className="text-slate-500">Security Checksum:</span> SHA256 Verified</div>
              <div><span className="text-slate-500">Sync Frequency:</span> Daily 00:00 UTC</div>
            </div>
            <div className="mt-6 flex justify-end">
              <button 
                onClick={() => setSelectedSourceKey(null)}
                className="px-4 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-200 font-semibold text-xs transition-colors"
              >
                Close Metadata Inspector
              </button>
            </div>
          </div>
        </div>
      )}
        </>
      )}
    </div>
  );
};

export default NationalDataSources;
