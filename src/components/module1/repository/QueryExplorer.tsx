import React, { useState } from 'react';

export const QueryExplorer: React.FC = () => {
  const [activeApi, setActiveApi] = useState<'region' | 'date' | 'latest'>('region');

  return (
    <div className="bg-[#111C2D] rounded-xl border border-slate-800 p-5 shadow-xl">
      <div className="flex items-center justify-between mb-4 border-b border-slate-800 pb-3">
        <div>
          <h3 className="text-md font-bold text-slate-100">Internal Service Query API Inspector</h3>
          <p className="text-xs text-slate-400">PostGIS spatial bounding box and temporal index query tester.</p>
        </div>
        <div className="flex space-x-2">
          <button 
            onClick={() => setActiveApi('region')}
            className={`px-3 py-1.5 rounded-lg text-xs font-semibold ${activeApi === 'region' ? 'bg-cyan-600 text-white' : 'bg-slate-800 text-slate-300'}`}
          >
            get_region()
          </button>
          <button 
            onClick={() => setActiveApi('date')}
            className={`px-3 py-1.5 rounded-lg text-xs font-semibold ${activeApi === 'date' ? 'bg-cyan-600 text-white' : 'bg-slate-800 text-slate-300'}`}
          >
            get_date()
          </button>
        </div>
      </div>

      <div className="bg-[#08111F] p-4 rounded-lg border border-slate-800 font-mono text-xs text-slate-300 space-y-3">
        <div>
          <span className="text-slate-500 block mb-1">// API Method Invocation</span>
          <span className="text-cyan-400">
            {activeApi === 'region' 
              ? 'repo.get_region(min_lat=13.0, max_lat=13.5, min_lon=80.0, max_lon=80.5)'
              : 'repo.get_date(date_str="2024-01-01")'}
          </span>
        </div>
        <div>
          <span className="text-slate-500 block mb-1">// Returned Spatial Payload Sample</span>
          <pre className="text-emerald-400 bg-slate-950 p-3 rounded-lg overflow-x-auto">
{`[
  {
    "observation_id": "OBS_IN_GRID_1300_8025_20240101",
    "observation_date": "2024-01-01",
    "geometry_wkt": "POINT(80.27 13.08)",
    "rainfall_mm": 14.5,
    "max_temperature_c": 34.2,
    "min_temperature_c": 24.1,
    "quality_score": 98.4
  }
]`}
          </pre>
        </div>
      </div>
    </div>
  );
};
