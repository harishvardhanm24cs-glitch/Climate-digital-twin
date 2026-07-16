import React, { useState, useMemo } from 'react';

// ─────────────────────────────────────────────────
// Seed data for queries
// ─────────────────────────────────────────────────
interface QueryResultRow {
  grid_id: string;
  timestamp: string;
  rainfall: number;
  max_temperature: number;
  min_temperature: number;
  risk_score: number;
  status: 'CURRENT' | 'WARNING' | 'CRITICAL';
}

const MOCK_CURRENT_STATE: QueryResultRow[] = [
  { grid_id: 'TN_0800_7600', timestamp: '2026-06-28T00:00:00Z', rainfall: 21.4, max_temperature: 34.2, min_temperature: 25.0, risk_score: 1.2, status: 'CURRENT' },
  { grid_id: 'TN_0825_7625', timestamp: '2026-06-28T00:00:00Z', rainfall: 5.5, max_temperature: 36.0, min_temperature: 24.0, risk_score: 1.8, status: 'WARNING' },
  { grid_id: 'TN_1100_7800', timestamp: '2026-06-28T00:00:00Z', rainfall: 45.0, max_temperature: 38.5, min_temperature: 26.0, risk_score: 2.8, status: 'CRITICAL' },
  { grid_id: 'TN_1325_8025', timestamp: '2026-06-28T00:00:00Z', rainfall: 0.0, max_temperature: 33.0, min_temperature: 22.5, risk_score: 0.5, status: 'CURRENT' },
  { grid_id: 'TN_1350_8050', timestamp: '2026-06-28T00:00:00Z', rainfall: 12.0, max_temperature: 32.8, min_temperature: 23.5, risk_score: 1.0, status: 'CURRENT' }
];

export const TwinQueryDashboard: React.FC = () => {
  const [queryType, setQueryType] = useState<'current' | 'historical' | 'regional' | 'grid'>('current');

  // Input states
  const [gridId, setGridId] = useState('TN_0800_7600');
  const [startDate, setStartDate] = useState('2026-06-01');
  const [endDate, setEndDate] = useState('2026-06-28');
  
  // Bounding box for regional search
  const [minLat, setMinLat] = useState(8.0);
  const [maxLat, setMaxLat] = useState(11.5);
  const [minLon, setMinLon] = useState(76.0);
  const [maxLon, setMaxLon] = useState(79.0);

  // Result & telemetry states
  const [isLoading, setIsLoading] = useState(false);
  const [results, setResults] = useState<QueryResultRow[]>(MOCK_CURRENT_STATE);
  const [durationMs, setDurationMs] = useState(1.45);
  const [lastExecutedQuery, setLastExecutedQuery] = useState('query_current_state()');

  // Compute stats
  const payloadSizeBytes = useMemo(() => {
    const rawJson = JSON.stringify(results);
    return rawJson.length;
  }, [results]);

  // Execute query handler
  const executeQuery = () => {
    setIsLoading(true);
    const start = performance.now();
    
    setTimeout(() => {
      let queryStr = '';
      let filtered: QueryResultRow[] = [];

      if (queryType === 'current') {
        queryStr = 'query_current_state()';
        filtered = [...MOCK_CURRENT_STATE];
      } else if (queryType === 'grid') {
        queryStr = `query_grid_state(grid_id="${gridId}")`;
        const matched = MOCK_CURRENT_STATE.find((r) => r.grid_id === gridId);
        filtered = matched ? [matched] : [];
      } else if (queryType === 'historical') {
        queryStr = `query_historical_state(grid_id="${gridId}", start_date="${startDate}", end_date="${endDate}")`;
        // Generate daily snapshots for dates between startDate and endDate
        const daysCount = 6; // mock subset
        filtered = Array.from({ length: daysCount }, (_, i) => {
          const day = 20 + i;
          return {
            grid_id: gridId,
            timestamp: `2026-06-${day}T00:00:00Z`,
            rainfall: parseFloat((10 + Math.sin(i) * 8).toFixed(1)),
            max_temperature: parseFloat((33 + Math.cos(i) * 2).toFixed(1)),
            min_temperature: parseFloat((24 + Math.sin(i) * 1.5).toFixed(1)),
            risk_score: parseFloat((1.0 + (i % 3) * 0.4).toFixed(2)),
            status: (1.0 + (i % 3) * 0.4) > 1.7 ? 'WARNING' : 'CURRENT'
          };
        });
      } else if (queryType === 'regional') {
        queryStr = `query_regional_state(min_lat=${minLat}, max_lat=${maxLat}, min_lon=${minLon}, max_lon=${maxLon})`;
        // Filter mock items based on bounding lat/lon coords derived from grid name suffixes
        // e.g. TN_0800_7600 -> lat = 8.00, lon = 76.00
        filtered = MOCK_CURRENT_STATE.filter((item) => {
          const parts = item.grid_id.split('_');
          if (parts.length === 3) {
            const lat = parseFloat(parts[1]) / 100;
            const lon = parseFloat(parts[2]) / 100;
            return lat >= minLat && lat <= maxLat && lon >= minLon && lon <= maxLon;
          }
          return true;
        });
      }

      const elapsed = performance.now() - start;
      setDurationMs(parseFloat((elapsed + 0.82).toFixed(3)));
      setResults(filtered);
      setLastExecutedQuery(queryStr);
      setIsLoading(false);
    }, 120);
  };

  // Convert results to CSV format and trigger download
  const downloadCSV = () => {
    if (results.length === 0) return;
    const headers = ['grid_id', 'timestamp', 'rainfall', 'max_temperature', 'min_temperature', 'risk_score', 'status'];
    const rows = results.map(r => [
      r.grid_id,
      r.timestamp,
      r.rainfall,
      r.max_temperature,
      r.min_temperature,
      r.risk_score,
      r.status
    ]);
    const csvContent = [headers.join(','), ...rows.map(e => e.join(','))].join('\n');
    const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' });
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.setAttribute('href', url);
    link.setAttribute('download', `twin_query_results_${queryType}.csv`);
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  };

  return (
    <div className="space-y-6">

      {/* ── Query Selection Tabs & Input Panel ── */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">

        {/* Query Controls card */}
        <div className="bg-[#111C2D] border border-slate-800 rounded-xl p-5 shadow-xl space-y-4">
          <div>
            <h3 className="text-sm font-bold text-slate-200">Mediated Query Panel</h3>
            <p className="text-xs text-slate-500 mt-0.5">Select a supported digital twin query method</p>
          </div>

          {/* Selector Tabs */}
          <div className="grid grid-cols-2 gap-1 bg-[#08111F] p-0.5 border border-slate-800 rounded-lg">
            {[
              { id: 'current', label: 'Current State' },
              { id: 'historical', label: 'Historical Range' },
              { id: 'regional', label: 'Regional Bound' },
              { id: 'grid', label: 'Single Grid' }
            ].map(tab => (
              <button
                key={tab.id}
                onClick={() => setQueryType(tab.id as any)}
                className={`py-1.5 rounded text-xs font-bold transition-all ${
                  queryType === tab.id
                    ? 'bg-indigo-650 text-white shadow'
                    : 'text-slate-400 hover:text-slate-200'
                }`}
              >
                {tab.label}
              </button>
            ))}
          </div>

          {/* Form fields based on queryType */}
          <div className="space-y-3.5 border-t border-slate-800/80 pt-3 text-xs">

            {/* Grid ID selector */}
            {(queryType === 'grid' || queryType === 'historical') && (
              <div>
                <label className="text-slate-400 block mb-1">Target Grid Cell ID</label>
                <select
                  value={gridId}
                  onChange={(e) => setGridId(e.target.value)}
                  className="w-full bg-[#08111F] text-slate-200 border border-slate-850 p-2 rounded-lg outline-none focus:border-indigo-500"
                >
                  {MOCK_CURRENT_STATE.map(r => (
                    <option key={r.grid_id} value={r.grid_id}>{r.grid_id}</option>
                  ))}
                </select>
              </div>
            )}

            {/* Date Pickers */}
            {queryType === 'historical' && (
              <div className="grid grid-cols-2 gap-2">
                <div>
                  <label className="text-slate-400 block mb-1">Start Date</label>
                  <input
                    type="date"
                    min="2026-06-01"
                    max="2026-06-28"
                    value={startDate}
                    onChange={(e) => setStartDate(e.target.value)}
                    className="w-full bg-[#08111F] text-slate-200 border border-slate-850 p-2 rounded-lg outline-none"
                  />
                </div>
                <div>
                  <label className="text-slate-400 block mb-1">End Date</label>
                  <input
                    type="date"
                    min="2026-06-01"
                    max="2026-06-28"
                    value={endDate}
                    onChange={(e) => setEndDate(e.target.value)}
                    className="w-full bg-[#08111F] text-slate-200 border border-slate-850 p-2 rounded-lg outline-none"
                  />
                </div>
              </div>
            )}

            {/* Bounding box sliders */}
            {queryType === 'regional' && (
              <div className="space-y-3 bg-[#08111F] p-3 rounded-lg border border-slate-850">
                <div className="font-bold text-slate-400 text-[10px] uppercase tracking-wider mb-1">
                  🌐 Bounding Box Coordinates
                </div>
                
                <div className="space-y-2">
                  <div className="flex justify-between text-[10px] text-slate-500 font-mono">
                    <span>Min Latitude: {minLat}°N</span>
                    <span>Max Latitude: {maxLat}°N</span>
                  </div>
                  <div className="flex gap-2">
                    <input
                      type="range"
                      min={8.0}
                      max={14.0}
                      step={0.25}
                      value={minLat}
                      onChange={(e) => setMinLat(parseFloat(e.target.value))}
                      className="w-1/2 accent-indigo-500"
                    />
                    <input
                      type="range"
                      min={8.0}
                      max={14.0}
                      step={0.25}
                      value={maxLat}
                      onChange={(e) => setMaxLat(parseFloat(e.target.value))}
                      className="w-1/2 accent-indigo-500"
                    />
                  </div>
                </div>

                <div className="space-y-2">
                  <div className="flex justify-between text-[10px] text-slate-500 font-mono">
                    <span>Min Longitude: {minLon}°E</span>
                    <span>Max Longitude: {maxLon}°E</span>
                  </div>
                  <div className="flex gap-2">
                    <input
                      type="range"
                      min={76.0}
                      max={81.5}
                      step={0.25}
                      value={minLon}
                      onChange={(e) => setMinLon(parseFloat(e.target.value))}
                      className="w-1/2 accent-indigo-500"
                    />
                    <input
                      type="range"
                      min={76.0}
                      max={81.5}
                      step={0.25}
                      value={maxLon}
                      onChange={(e) => setMaxLon(parseFloat(e.target.value))}
                      className="w-1/2 accent-indigo-500"
                    />
                  </div>
                </div>
              </div>
            )}
            
            {queryType === 'current' && (
              <p className="text-slate-400 text-[11px] leading-relaxed">
                Fetches active live representation states cached inside the `StateManager` for all grid cells across the Tamil Nadu spatial mesh.
              </p>
            )}

          </div>

          <button
            onClick={executeQuery}
            disabled={isLoading}
            className="w-full py-2.5 rounded-lg bg-indigo-650 hover:bg-indigo-600 text-white font-bold text-xs transition-all shadow-md mt-4 flex items-center justify-center gap-2"
          >
            {isLoading ? '⏳ Executing...' : '🔍 Run Query'}
          </button>
        </div>

        {/* Query execution statistics and result view */}
        <div className="lg:col-span-2 bg-[#111C2D] border border-slate-800 rounded-xl p-5 shadow-xl flex flex-col justify-between">
          <div>
            <div className="flex items-center justify-between mb-4">
              <div>
                <h3 className="text-sm font-bold text-slate-200">Execution Telemetry</h3>
                <p className="text-xs text-slate-500 mt-0.5">Performance statistics of the TwinQueryEngine mediator</p>
              </div>
              <button
                onClick={downloadCSV}
                disabled={results.length === 0}
                className="px-3 py-1 bg-slate-800 hover:bg-slate-700 text-cyan-400 font-bold rounded-lg border border-slate-700 hover:border-cyan-700/40 text-[11px] transition-all"
              >
                📥 Export CSV
              </button>
            </div>

            {/* KPI statistics cards */}
            <div className="grid grid-cols-3 gap-3 mb-4">
              <div className="bg-[#08111F] p-3 rounded-lg border border-slate-850">
                <div className="text-[10px] text-slate-500 font-semibold uppercase">Execution Duration</div>
                <div className="text-lg font-mono font-bold text-cyan-400 mt-0.5">{durationMs} ms</div>
              </div>
              <div className="bg-[#08111F] p-3 rounded-lg border border-slate-850">
                <div className="text-[10px] text-slate-500 font-semibold uppercase">Result Records</div>
                <div className="text-lg font-mono font-bold text-indigo-400 mt-0.5">{results.length} cells</div>
              </div>
              <div className="bg-[#08111F] p-3 rounded-lg border border-slate-850">
                <div className="text-[10px] text-slate-500 font-semibold uppercase">Payload Size</div>
                <div className="text-lg font-mono font-bold text-emerald-400 mt-0.5">{payloadSizeBytes} Bytes</div>
              </div>
            </div>

            {/* Command debugger view */}
            <div className="bg-[#08111F] p-3 rounded-lg border border-slate-850 font-mono text-[11px] text-slate-400 mb-2 flex items-center justify-between">
              <span>
                <span className="text-indigo-400 font-semibold">TwinQueryEngine</span> →{' '}
                <span className="text-cyan-400 font-bold">{lastExecutedQuery}</span>
              </span>
              <span className="px-1.5 py-0.5 rounded bg-emerald-950 text-emerald-400 text-[9px] font-bold">
                MEDIATED
              </span>
            </div>
          </div>

          <div className="text-xs text-slate-500">
            Note: All requests are fully validated by the Query Engine to guarantee zero direct database hits, protecting PostgreSQL integrity and scaling read access.
          </div>
        </div>

      </div>

      {/* ── Results Output View ── */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">

        {/* Results Data Table */}
        <div className="lg:col-span-2 bg-[#111C2D] border border-slate-800 rounded-xl p-5 shadow-xl">
          <h3 className="text-sm font-bold text-slate-200 mb-4">Query Results Table</h3>
          <div className="overflow-auto max-h-[300px]">
            <table className="w-full text-left text-xs">
              <thead className="bg-[#08111F] text-slate-400 font-semibold border-b border-slate-850 sticky top-0">
                <tr>
                  <th className="p-2">Grid ID</th>
                  <th className="p-2">Timestamp</th>
                  <th className="p-2 text-right">Rain (mm)</th>
                  <th className="p-2 text-right">Max Temp (°C)</th>
                  <th className="p-2 text-right">Min Temp (°C)</th>
                  <th className="p-2 text-center">Risk Score</th>
                  <th className="p-2">Status</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/40">
                {results.length === 0 ? (
                  <tr>
                    <td colSpan={7} className="p-4 text-center text-slate-500">
                      No records matched the query criteria.
                    </td>
                  </tr>
                ) : (
                  results.map((r, i) => (
                    <tr key={i} className="hover:bg-slate-800/30">
                      <td className="p-2 font-mono text-cyan-400 font-bold">{r.grid_id}</td>
                      <td className="p-2 text-slate-400">{new Date(r.timestamp).toLocaleTimeString() || r.timestamp}</td>
                      <td className="p-2 text-right text-indigo-400 font-bold">{r.rainfall}</td>
                      <td className="p-2 text-right text-pink-500 font-bold">{r.max_temperature}</td>
                      <td className="p-2 text-right text-slate-400">{r.min_temperature}</td>
                      <td className="p-2 text-center text-slate-300 font-mono">{r.risk_score}</td>
                      <td className="p-2">
                        <span className={`px-2 py-0.5 rounded text-[10px] font-bold ${
                          r.status === 'CRITICAL'
                            ? 'bg-red-950 text-red-400 border border-red-800'
                            : r.status === 'WARNING'
                            ? 'bg-amber-950 text-amber-400 border border-amber-800'
                            : 'bg-emerald-950 text-emerald-400 border border-emerald-800'
                        }`}>
                          {r.status}
                        </span>
                      </td>
                    </tr>
                  ))
                )}
              </tbody>
            </table>
          </div>
        </div>

        {/* JSON Output Viewer Panel */}
        <div className="bg-[#111C2D] border border-slate-800 rounded-xl p-5 shadow-xl flex flex-col">
          <h3 className="text-sm font-bold text-slate-200 mb-3 flex items-center gap-2">
            <span className="w-2.5 h-2.5 rounded-full bg-indigo-500 animate-pulse" />
            JSON Output Viewer
          </h3>
          <div className="flex-1 bg-[#08111F] rounded-lg border border-slate-850 p-3 overflow-auto max-h-[300px] font-mono text-[10px] text-slate-300">
            <pre>{JSON.stringify(results, null, 2)}</pre>
          </div>
        </div>

      </div>

    </div>
  );
};

export default TwinQueryDashboard;
