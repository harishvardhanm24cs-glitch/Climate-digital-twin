import React from 'react';

export const CanonicalSchemaViewer: React.FC = () => {
  const fields = [
    { field: 'observation_id', type: 'String', desc: 'Unique spatial-temporal grid ID', sample: 'OBS_IN_GRID_1300_8025_20240101' },
    { field: 'observation_date', type: 'Date (ISO)', desc: 'ISO 8601 YYYY-MM-DD timestamp', sample: '2024-01-01' },
    { field: 'latitude', type: 'Float64', desc: 'WGS84 EPSG:4326 Latitude', sample: '13.08° N' },
    { field: 'longitude', type: 'Float64', desc: 'WGS84 EPSG:4326 Longitude', sample: '80.27° E' },
    { field: 'rainfall_mm', type: 'Float32', desc: 'Daily Precipitation (mm/day)', sample: '14.5 mm' },
    { field: 'max_temperature_c', type: 'Float32', desc: 'Daily Max Temperature (°C)', sample: '34.2 °C' },
    { field: 'min_temperature_c', type: 'Float32', desc: 'Daily Min Temperature (°C)', sample: '24.1 °C' },
    { field: 'source', type: 'String', desc: 'Provider agency feed', sample: 'IMD' },
    { field: 'quality_score', type: 'Float32', desc: 'Phase 1.3 QA Validation Score', sample: '98.4%' }
  ];

  return (
    <div className="bg-[#111C2D] rounded-xl border border-slate-800 p-5 shadow-xl">
      <h3 className="text-md font-bold text-slate-100 mb-3">Canonical Climate Observation Schema Inspector</h3>
      <p className="text-xs text-slate-400 mb-4">Unified Master schema establishing the single source of truth for downstream Digital Twin cores and AI prediction models.</p>
      <div className="overflow-x-auto">
        <table className="w-full text-left text-xs text-slate-300">
          <thead className="bg-[#08111F] text-slate-400 font-semibold border-b border-slate-800">
            <tr>
              <th className="p-2.5">Field Name</th>
              <th className="p-2.5">Data Type</th>
              <th className="p-2.5">Description</th>
              <th className="p-2.5">Canonical Sample</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-800/60">
            {fields.map((f, i) => (
              <tr key={i} className="hover:bg-[#16253A]/40 font-mono">
                <td className="p-2.5 font-bold text-cyan-400">{f.field}</td>
                <td className="p-2.5 text-slate-400">{f.type}</td>
                <td className="p-2.5 text-slate-300 font-sans">{f.desc}</td>
                <td className="p-2.5 text-emerald-400 font-bold">{f.sample}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
};
