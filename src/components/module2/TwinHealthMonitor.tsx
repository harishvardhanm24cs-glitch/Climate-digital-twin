import React, { useState } from 'react';

// ─────────────────────────────────────────────────
// Seed Prometheus Exposition metrics text
// ─────────────────────────────────────────────────
const SEED_PROMETHEUS_METRICS = `# HELP twin_status Overall system status health score (1=HEALTHY, 0.5=DEGRADED, 0=UNHEALTHY)
# TYPE twin_status gauge
twin_status 1
# HELP twin_database_connection_status Database connection status (1=OK, 0=Failed)
# TYPE twin_database_connection_status gauge
twin_database_connection_status 1
# HELP twin_database_postgis_status PostGIS extension availability status
# TYPE twin_database_postgis_status gauge
twin_database_postgis_status 1
# HELP twin_database_tables_status Core schema tables existence status
# TYPE twin_database_tables_status gauge
twin_database_tables_status 1
# HELP twin_database_index_status Spatial indexing availability status
# TYPE twin_database_index_status gauge
twin_database_index_status 1
# HELP twin_database_records_total Total climate grid cell records in database
# TYPE twin_database_records_total gauge
twin_database_records_total 12840
# HELP twin_database_query_latency_ms Database raw ping execution query latency in milliseconds
# TYPE twin_database_query_latency_ms gauge
twin_database_query_latency_ms 1.45
# HELP twin_database_geometry_validity Geometry coordinate validity checks
# TYPE twin_database_geometry_validity gauge
twin_database_geometry_validity 1
# HELP twin_pipeline_last_run_status Last pipeline run status (1=SUCCESS, 0.5=RUNNING, 0=FAILED)
# TYPE twin_pipeline_last_run_status gauge
twin_pipeline_last_run_status 1
# HELP twin_sync_runs_total Total state synchronization iterations run historically
# TYPE twin_sync_runs_total gauge
twin_sync_runs_total 124
# HELP twin_sync_success_rate_percent Success percentage rate of state sync operations
# TYPE twin_sync_success_rate_percent gauge
twin_sync_success_rate_percent 98.4
# HELP twin_state_active_grids_total Number of grid cell state snapshots loaded in memory
# TYPE twin_state_active_grids_total gauge
twin_state_active_grids_total 5
# HELP twin_state_cache_memory_bytes StateManager cache data memory footprint in bytes
# TYPE twin_state_cache_memory_bytes gauge
twin_state_cache_memory_bytes 4120
# HELP twin_memory_host_percent Percentage of host physical memory used
# TYPE twin_memory_host_percent gauge
twin_memory_host_percent 42.5
# HELP twin_memory_process_rss_bytes Resident Set Size memory footprint of Python process in bytes
# TYPE twin_memory_process_rss_bytes gauge
twin_memory_process_rss_bytes 125829120
# HELP twin_perf_state_refresh_latency_ms Average duration for twin state refresh operations in milliseconds
# TYPE twin_perf_state_refresh_latency_ms gauge
twin_perf_state_refresh_latency_ms 0.82
# HELP twin_perf_tile_rendering_latency_ms Average duration for map tile PNG draws in milliseconds
# TYPE twin_perf_tile_rendering_latency_ms gauge
twin_perf_tile_rendering_latency_ms 42.15`;

export const TwinHealthMonitor: React.FC = () => {
  const [showPrometheus, setShowPrometheus] = useState(false);
  const [isCopied, setIsCopied] = useState(false);

  const copyToClipboard = () => {
    navigator.clipboard.writeText(SEED_PROMETHEUS_METRICS);
    setIsCopied(true);
    setTimeout(() => setIsCopied(false), 2000);
  };

  return (
    <div className="space-y-6">

      {/* ── Top Dashboard Header with Overall Score Gauge ── */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">

        {/* Gauge card */}
        <div className="bg-[#111C2D] border border-slate-800 rounded-xl p-5 shadow-xl flex items-center justify-between gap-6">
          <div className="space-y-1">
            <div className="text-[10px] text-indigo-400 font-bold uppercase tracking-wider">Overall Status</div>
            <h3 className="text-2xl font-extrabold text-white">98% HEALTHY</h3>
            <p className="text-xs text-slate-500">All database locks, cache pools, and sync cycles operational</p>
          </div>
          
          {/* Radial progress circle */}
          <div className="relative w-20 h-20">
            <svg className="w-full h-full transform -rotate-90" viewBox="0 0 36 36">
              <path
                className="text-slate-800"
                strokeWidth="3.5"
                stroke="currentColor"
                fill="none"
                d="M18 2.0845 a 15.9155 15.9155 0 0 1 0 31.831 a 15.9155 15.9155 0 0 1 0 -31.831"
              />
              <path
                className="text-emerald-500"
                strokeDasharray="98, 100"
                strokeWidth="3.5"
                strokeLinecap="round"
                stroke="currentColor"
                fill="none"
                d="M18 2.0845 a 15.9155 15.9155 0 0 1 0 31.831 a 15.9155 15.9155 0 0 1 0 -31.831"
              />
            </svg>
            <div className="absolute inset-0 flex items-center justify-center text-xs font-bold text-slate-200">
              98%
            </div>
          </div>
        </div>

        {/* Memory status bar card */}
        <div className="bg-[#111C2D] border border-slate-800 rounded-xl p-5 shadow-xl space-y-3">
          <div className="flex justify-between items-center text-xs">
            <span className="text-slate-400 font-semibold">Host Physical Memory</span>
            <span className="font-mono text-cyan-400 font-bold">16.0 GB Total</span>
          </div>
          <div className="w-full bg-[#08111F] rounded-full h-3 border border-slate-850 overflow-hidden">
            <div className="bg-gradient-to-r from-cyan-600 to-indigo-600 h-full rounded-full" style={{ width: '42.5%' }} />
          </div>
          <div className="flex justify-between items-center text-[10px] text-slate-500 font-mono">
            <span>6.8 GB Used</span>
            <span>42.5% Utilised</span>
          </div>
        </div>

        {/* Python Process statistics */}
        <div className="bg-[#111C2D] border border-slate-800 rounded-xl p-5 shadow-xl space-y-2 text-xs">
          <div className="flex justify-between">
            <span className="text-slate-400">Process RSS Memory</span>
            <span className="font-mono text-slate-200 font-bold">120.0 MB</span>
          </div>
          <div className="flex justify-between">
            <span className="text-slate-400">Cache Active Grids</span>
            <span className="font-mono text-slate-200 font-bold">5 cells loaded</span>
          </div>
          <div className="flex justify-between">
            <span className="text-slate-400">Cache Size Est.</span>
            <span className="font-mono text-slate-200 font-bold">4,120 Bytes</span>
          </div>
        </div>

      </div>

      {/* ── Sub-systems Indicator Cards ── */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">

        {/* Database */}
        <div className="bg-[#111C2D] border border-slate-800 rounded-xl p-4 shadow-lg space-y-3">
          <h4 className="text-xs font-bold text-slate-300 border-b border-slate-800/80 pb-2">💾 Database & PostGIS</h4>
          <div className="space-y-1.5 text-[11px] font-mono">
            <div className="flex justify-between">
              <span className="text-slate-500">Connection</span>
              <span className="text-emerald-400 font-bold">✓ Connected</span>
            </div>
            <div className="flex justify-between">
              <span className="text-slate-500">PostGIS Ext</span>
              <span className="text-emerald-400 font-bold">✓ Enabled</span>
            </div>
            <div className="flex justify-between">
              <span className="text-slate-500">Spatial Index</span>
              <span className="text-emerald-400 font-bold">✓ GiST Active</span>
            </div>
            <div className="flex justify-between">
              <span className="text-slate-500">Query Latency</span>
              <span className="text-cyan-400 font-bold">1.45 ms</span>
            </div>
          </div>
        </div>

        {/* Data Freshness */}
        <div className="bg-[#111C2D] border border-slate-800 rounded-xl p-4 shadow-lg space-y-3">
          <h4 className="text-xs font-bold text-slate-300 border-b border-slate-800/80 pb-2">⏱ Data Freshness</h4>
          <div className="space-y-1.5 text-[11px] font-mono">
            <div className="flex justify-between">
              <span className="text-slate-500">Freshness Score</span>
              <span className="text-emerald-400 font-bold">100% Fresh</span>
            </div>
            <div className="flex justify-between">
              <span className="text-slate-500">Last Refresh</span>
              <span className="text-slate-200">Today, 01:10 AM</span>
            </div>
            <div className="flex justify-between">
              <span className="text-slate-500">Validation Status</span>
              <span className="text-emerald-400 font-bold">✓ Schema OK</span>
            </div>
            <div className="flex justify-between">
              <span className="text-slate-500">Warnings/Flags</span>
              <span className="text-slate-400">0 Active</span>
            </div>
          </div>
        </div>

        {/* State Sync */}
        <div className="bg-[#111C2D] border border-slate-800 rounded-xl p-4 shadow-lg space-y-3">
          <h4 className="text-xs font-bold text-slate-300 border-b border-slate-800/80 pb-2">🔄 Synchronization Loop</h4>
          <div className="space-y-1.5 text-[11px] font-mono">
            <div className="flex justify-between">
              <span className="text-slate-500">Sync Status</span>
              <span className="text-emerald-400 font-bold">✓ Synced</span>
            </div>
            <div className="flex justify-between">
              <span className="text-slate-500">Total Sync Runs</span>
              <span className="text-slate-200">124 cycles</span>
            </div>
            <div className="flex justify-between">
              <span className="text-slate-500">Success Rate</span>
              <span className="text-emerald-400 font-bold">98.4%</span>
            </div>
            <div className="flex justify-between">
              <span className="text-slate-500">Avg Sync Time</span>
              <span className="text-cyan-400 font-bold">0.82 ms</span>
            </div>
          </div>
        </div>

        {/* Grid Coverage */}
        <div className="bg-[#111C2D] border border-slate-800 rounded-xl p-4 shadow-lg space-y-3">
          <h4 className="text-xs font-bold text-slate-300 border-b border-slate-800/80 pb-2">🗺 Grid Coverage</h4>
          <div className="space-y-1.5 text-[11px] font-mono">
            <div className="flex justify-between">
              <span className="text-slate-500">Grid Resolution</span>
              <span className="text-slate-200">0.25° Mesh</span>
            </div>
            <div className="flex justify-between">
              <span className="text-slate-500">Registered Cells</span>
              <span className="text-cyan-400 font-bold">5 cells</span>
            </div>
            <div className="flex justify-between">
              <span className="text-slate-500">Missing Coverage</span>
              <span className="text-emerald-400 font-bold">0 cells (0%)</span>
            </div>
            <div className="flex justify-between">
              <span className="text-slate-500">Region Boundary</span>
              <span className="text-slate-400">Tamil Nadu</span>
            </div>
          </div>
        </div>

      </div>

      {/* ── Prometheus Exposition Panel ── */}
      <div className="bg-[#111C2D] border border-slate-800 rounded-xl p-5 shadow-xl flex flex-col">
        <div className="flex justify-between items-center mb-4">
          <div>
            <h3 className="text-sm font-bold text-slate-200">Prometheus Exposition Text</h3>
            <p className="text-xs text-slate-500 mt-0.5">Expose operational metrics for system scraping</p>
          </div>
          <div className="flex gap-2">
            <button
              onClick={copyToClipboard}
              className="px-3 py-1 bg-slate-800 hover:bg-slate-700 text-cyan-400 font-bold rounded-lg border border-slate-700 hover:border-cyan-700/40 text-[11px] transition-all"
            >
              {isCopied ? '✓ Copied!' : '📋 Copy Metrics'}
            </button>
            <button
              onClick={() => setShowPrometheus(!showPrometheus)}
              className="px-3 py-1 bg-indigo-650 hover:bg-indigo-600 text-white font-bold rounded-lg text-[11px] transition-all"
            >
              {showPrometheus ? 'Hide Panel' : 'Show Panel'}
            </button>
          </div>
        </div>

        {showPrometheus && (
          <div className="bg-[#08111F] rounded-lg border border-slate-850 p-4 font-mono text-[10.5px] text-emerald-400 overflow-auto max-h-60 leading-relaxed select-all">
            <pre>{SEED_PROMETHEUS_METRICS}</pre>
          </div>
        )}
      </div>

    </div>
  );
};

export default TwinHealthMonitor;
