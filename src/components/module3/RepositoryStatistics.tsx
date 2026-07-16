import React from 'react';

interface Stats {
  totalFiles: number;
  totalApiCalls: number;
  cacheHits: number;
  cacheMisses: number;
  avgLatencyMs: number;
  lastBuildDurationMs: number;
}

export const RepositoryStatistics: React.FC<Stats> = ({
  totalFiles, totalApiCalls, cacheHits, cacheMisses, avgLatencyMs, lastBuildDurationMs
}) => {
  const hitRate = totalApiCalls > 0 ? Math.round((cacheHits / totalApiCalls) * 100) : 0;

  const metrics = [
    { label: 'Total Output Files', value: String(totalFiles), icon: '📁', color: 'text-cyan-400' },
    { label: 'API Calls Served', value: String(totalApiCalls), icon: '📡', color: 'text-indigo-400' },
    { label: 'Cache Hit Rate', value: `${hitRate}%`, icon: '⚡', color: 'text-emerald-400' },
    { label: 'Avg Latency', value: `${avgLatencyMs} ms`, icon: '⏱️', color: 'text-amber-400' },
    { label: 'Cache Hits', value: String(cacheHits), icon: '✓', color: 'text-emerald-400' },
    { label: 'Build Duration', value: `${lastBuildDurationMs} ms`, icon: '🏗️', color: 'text-slate-300' },
  ];

  return (
    <div className="bg-[#111C2D] border border-slate-800 rounded-xl p-5 shadow-xl space-y-4">
      <div>
        <h3 className="text-sm font-bold text-slate-200 uppercase tracking-wider">Repository Performance Metrics</h3>
        <p className="text-[10px] text-slate-500 mt-0.5">Operational stats across the intelligence repository layer</p>
      </div>

      <div className="grid grid-cols-2 md:grid-cols-3 gap-3">
        {metrics.map((m, i) => (
          <div key={i} className="bg-[#08111F] border border-slate-850 rounded-lg p-3 flex items-center gap-3">
            <span className="text-xl">{m.icon}</span>
            <div>
              <div className="text-[9px] text-slate-500 uppercase tracking-wider font-semibold">{m.label}</div>
              <div className={`text-lg font-black font-mono ${m.color}`}>{m.value}</div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};
export default RepositoryStatistics;
