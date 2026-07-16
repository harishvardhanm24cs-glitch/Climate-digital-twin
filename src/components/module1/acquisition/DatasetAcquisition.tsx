import React, { useState } from 'react';
import { DatasetCard, AcquisitionDataset } from './DatasetCard';
import { ImportQueue } from './ImportQueue';
import { DatasetPreview } from './DatasetPreview';
import { StatisticsPanel } from './StatisticsPanel';

export const DatasetAcquisition: React.FC = () => {
  const [selectedDataset, setSelectedDataset] = useState<AcquisitionDataset | null>(null);

  const mockDatasets: AcquisitionDataset[] = [
    {
      id: 'DS_IMD_RAIN',
      name: 'IMD Daily Rainfall Grids',
      source: 'IMD Rainfall',
      fileType: 'NetCDF (.nc)',
      coverage: 'Tamil Nadu & All-India Mesh',
      resolution: '0.25° x 0.25°',
      fileSizeMb: 2400,
      status: 'Imported',
      progressPct: 100,
      variablesCount: 4,
      dimensionsSummary: '365 time x 129 lat x 135 lon'
    },
    {
      id: 'DS_IMD_MAXT',
      name: 'IMD Maximum Temperature Grids',
      source: 'IMD Maximum Temperature',
      fileType: 'GRD Binary (.grd)',
      coverage: 'All-India Mesh',
      resolution: '0.25° x 0.25°',
      fileSizeMb: 980,
      status: 'Imported',
      progressPct: 100,
      variablesCount: 3,
      dimensionsSummary: '365 time x 129 lat x 135 lon'
    },
    {
      id: 'DS_IMD_MINT',
      name: 'IMD Minimum Temperature Grids',
      source: 'IMD Minimum Temperature',
      fileType: 'GRD Binary (.grd)',
      coverage: 'All-India Mesh',
      resolution: '0.25° x 0.25°',
      fileSizeMb: 950,
      status: 'Imported',
      progressPct: 100,
      variablesCount: 3,
      dimensionsSummary: '365 time x 129 lat x 135 lon'
    },
    {
      id: 'DS_INSAT_LST',
      name: 'INSAT Land Surface Temperature',
      source: 'INSAT LST',
      fileType: 'NetCDF (.nc)',
      coverage: 'Indian Subcontinent',
      resolution: '1 km Thermal',
      fileSizeMb: 1800,
      status: 'Waiting',
      progressPct: 0,
      variablesCount: 2,
      dimensionsSummary: 'Queued Stream'
    }
  ];

  return (
    <div className="min-h-screen bg-[#08111F] text-slate-100 p-6 font-sans antialiased">
      {/* Control Center Header */}
      <header className="mb-6 flex flex-col md:flex-row md:items-center justify-between border-b border-slate-800 pb-5">
        <div>
          <div className="flex items-center space-x-3">
            <span className="px-2.5 py-1 rounded bg-cyan-500/10 text-cyan-400 border border-cyan-500/30 text-xs font-bold uppercase tracking-widest">
              Module 1 - Phase 1.2
            </span>
            <span className="text-xs text-slate-400">Climate Dataset Acquisition System</span>
          </div>
          <h1 className="text-2xl md:text-3xl font-extrabold tracking-tight mt-1 text-slate-100">
            National Climate Dataset Control Center
          </h1>
          <p className="text-xs text-slate-400 mt-0.5">
            Lazy Structural Header Inspection & Dataset Registration (NetCDF • GRD • GeoTIFF • CSV)
          </p>
        </div>
        <div className="mt-4 md:mt-0 flex items-center space-x-3">
          <span className="inline-flex items-center px-3 py-1.5 rounded-lg bg-emerald-950/80 border border-emerald-800/60 text-emerald-400 text-xs font-semibold">
            <span className="w-2 h-2 rounded-full bg-emerald-400 mr-2 animate-pulse" /> Acquisition Pipeline Active
          </span>
        </div>
      </header>

      {/* High Level Telemetry Widgets */}
      <StatisticsPanel />

      {/* Main Layout Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 mb-6">
        {/* Left 2 Columns: Dataset Cards */}
        <div className="lg:col-span-2 space-y-4">
          <div className="flex items-center justify-between mb-2">
            <h2 className="text-md font-bold text-slate-200 tracking-wide">Acquired Official Datasets</h2>
            <span className="text-xs text-slate-400">Showing 4 National Datasets</span>
          </div>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {mockDatasets.map((ds) => (
              <DatasetCard 
                key={ds.id} 
                dataset={ds} 
                onSelectPreview={(selected) => setSelectedDataset(selected)} 
              />
            ))}
          </div>
        </div>

        {/* Right Column: Structure Inspector & Preview Panel */}
        <div className="space-y-6">
          <DatasetPreview dataset={selectedDataset} />
        </div>
      </div>

      {/* Bottom Full Row: Live Import Queue */}
      <ImportQueue />
    </div>
  );
};

export default DatasetAcquisition;
