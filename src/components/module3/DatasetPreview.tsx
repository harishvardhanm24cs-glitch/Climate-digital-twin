import React from 'react';

const PREVIEW_ROWS = [
  { grid_id: 'TN_0800_7600', timestamp: '2026-06-28T01:46:00Z', rainfall: 21.4, max_temp: 34.2, temp_range: 9.2, drought_index: 0.1, z_score: 0.88, quality_idx: 0.95 },
  { grid_id: 'TN_0825_7625', timestamp: '2026-06-28T01:46:00Z', rainfall: 5.5, max_temp: 36.0, temp_range: 12.0, drought_index: 1.8, z_score: 1.6, quality_idx: 0.95 },
  { grid_id: 'TN_1100_7800', timestamp: '2026-06-28T01:46:00Z', rainfall: 45.0, max_temp: 38.5, temp_range: 12.5, drought_index: 2.1, z_score: 2.6, quality_idx: 0.95 },
  { grid_id: 'TN_1325_8025', timestamp: '2026-06-28T01:46:00Z', rainfall: 0.0, max_temp: 33.0, temp_range: 10.5, drought_index: 0.3, z_score: 0.4, quality_idx: 0.95 },
  { grid_id: 'TN_1350_8050', timestamp: '2026-06-28T01:46:00Z', rainfall: 12.0, max_temp: 32.8, temp_range: 9.3, drought_index: 0.8, z_score: 0.32, quality_idx: 0.95 }
];

export const DatasetPreview: React.FC = () => {
  return (
    <div className="bg-[#111C2D] border border-slate-800 rounded-xl p-5 shadow-xl space-y-4">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 pb-3 border-b border-slate-800/80">
        <div>
          <h3 className="text-sm font-bold text-slate-200 uppercase tracking-wider">AI Ready Dataset Preview</h3>
          <p className="text-[10px] text-slate-500">First 5 records of generated feature rows (total 4.2M rows compiled)</p>
        </div>
        <div className="flex gap-2">
          <button className="bg-cyan-600/10 hover:bg-cyan-600/20 text-cyan-400 border border-cyan-500/30 px-3 py-1.5 rounded-lg text-[10.5px] font-bold uppercase transition-all shadow-sm">
            Export CSV
          </button>
          <button className="bg-indigo-600/15 hover:bg-indigo-600/25 text-indigo-400 border border-indigo-500/30 px-3 py-1.5 rounded-lg text-[10.5px] font-bold uppercase transition-all shadow-sm">
            Export Parquet
          </button>
        </div>
      </div>

      <div className="overflow-x-auto">
        <table className="w-full text-xs text-left min-w-[700px]">
          <thead className="bg-[#08111F] text-slate-400 font-semibold border-b border-slate-850">
            <tr>
              <th className="p-2.5">Grid ID</th>
              <th className="p-2.5">Timestamp</th>
              <th className="p-2.5 text-right">Rainfall (mm)</th>
              <th className="p-2.5 text-right">Max Temp (°C)</th>
              <th className="p-2.5 text-right">Temp Range</th>
              <th className="p-2.5 text-right">Drought Index</th>
              <th className="p-2.5 text-right">Z-Score</th>
              <th className="p-2.5 text-right">Quality Index</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-800/40 font-mono text-[10.5px]">
            {PREVIEW_ROWS.map((r, i) => (
              <tr key={i} className="hover:bg-slate-800/20">
                <td className="p-2.5 text-slate-200 font-bold">{r.grid_id}</td>
                <td className="p-2.5 text-slate-500">{r.timestamp}</td>
                <td className="p-2.5 text-right text-cyan-400">{r.rainfall}</td>
                <td className="p-2.5 text-right text-rose-500">{r.max_temp}</td>
                <td className="p-2.5 text-right text-slate-400">{r.temp_range}</td>
                <td className="p-2.5 text-right text-amber-500">{r.drought_index}</td>
                <td className="p-2.5 text-right text-indigo-400">{r.z_score}</td>
                <td className="p-2.5 text-right text-emerald-400">{r.quality_idx}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
};
export default DatasetPreview;
