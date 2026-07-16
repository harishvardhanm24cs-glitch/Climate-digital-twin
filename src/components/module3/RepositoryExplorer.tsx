import React, { useState } from 'react';

interface EndpointEntry {
  method: string;
  name: string;
  returns: string;
  phase: string;
}

const ENDPOINTS: EndpointEntry[] = [
  { method: 'getCurrentAnalysis()',   returns: 'Regional, Seasonal, Trend Analysis',  phase: '3.1' },
  { method: 'getHistoricalAnalysis()', returns: 'Trend analysis history',              phase: '3.1' },
  { method: 'getRegionalSummary()',   returns: 'District-level analysis summary',       phase: '3.1' },
  { method: 'getCurrentFeatures()',   returns: 'Temporal, Spatial, Climate Features',  phase: '3.2' },
  { method: 'getCurrentIndices()',    returns: 'Rainfall, Temperature, Heat Indices',  phase: '3.3' },
  { method: 'getDistrictSummary()',   returns: 'District index scores and rankings',   phase: '3.3' },
  { method: 'getCurrentAnomalies()',  returns: 'Rainfall, Temp, District Anomalies',  phase: '3.4' },
  { method: 'getMetadata()',          returns: 'Version, Lineage, Timestamp, Source',  phase: '3.5' },
  { method: 'getCacheStatus()',       returns: 'Cache keys, size, TTL status',         phase: '3.5' },
];

interface ExplorerProps {}

export const RepositoryExplorer: React.FC<ExplorerProps> = () => {
  const [search, setSearch] = useState('');

  const filtered = ENDPOINTS.filter(e =>
    e.method.toLowerCase().includes(search.toLowerCase()) ||
    e.returns.toLowerCase().includes(search.toLowerCase())
  );

  return (
    <div className="bg-[#111C2D] border border-slate-800 rounded-xl p-5 shadow-xl space-y-4">
      <div className="flex items-center justify-between gap-4">
        <div>
          <h3 className="text-sm font-bold text-slate-200 uppercase tracking-wider">Repository API Explorer</h3>
          <p className="text-[10px] text-slate-500 mt-0.5">Internal service methods — no SQL, no REST</p>
        </div>
        <input
          type="text"
          value={search}
          onChange={e => setSearch(e.target.value)}
          placeholder="Search endpoints..."
          aria-label="Search repository endpoints"
          className="bg-[#08111F] border border-slate-800 text-slate-300 text-xs px-3 py-1.5 rounded-lg outline-none w-44 placeholder:text-slate-600"
        />
      </div>

      <div className="overflow-auto max-h-64">
        <table className="w-full text-xs text-left">
          <thead className="bg-[#08111F] text-slate-500 font-semibold border-b border-slate-800 sticky top-0">
            <tr>
              <th className="p-2">Method</th>
              <th className="p-2">Returns</th>
              <th className="p-2 text-center">Phase</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-800/40">
            {filtered.map((e, i) => (
              <tr key={i} className="hover:bg-slate-800/20">
                <td className="p-2 font-mono text-cyan-400 font-bold text-[11px]">{e.method}</td>
                <td className="p-2 text-slate-300">{e.returns}</td>
                <td className="p-2 text-center">
                  <span className="text-[9px] bg-indigo-500/10 border border-indigo-500/30 text-indigo-400 px-1.5 py-0.5 rounded font-bold">
                    Phase {e.phase}
                  </span>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
};
export default RepositoryExplorer;
