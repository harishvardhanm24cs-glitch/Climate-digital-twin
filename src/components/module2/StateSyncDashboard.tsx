import React, { useState, useEffect } from 'react';

interface SyncEvent {
  sync_id: string;
  timestamp: string;
  status: 'SUCCESS' | 'FAILED';
  counts: { added: number; updated: number; unchanged: number; pending: number };
  added_grids: string[];
  updated_grids: string[];
  duration_seconds: number;
}

// Simulate a sync event feed
function generateSyncEvent(offset: number): SyncEvent {
  const seed = offset * 1664525 + 1013904223;
  const updated = (seed % 5) + 1;
  const added = offset === 0 ? 1 : 0;
  return {
    sync_id: `sync-${Math.abs(seed % 0xffff).toString(16).padStart(4, '0')}`,
    timestamp: new Date(Date.now() - offset * 180000).toISOString(),
    status: 'SUCCESS',
    counts: { added, updated, unchanged: 4 - updated, pending: 0 },
    added_grids: added > 0 ? [`TN_${(1350 + offset * 25).toString().padStart(4,'0')}_8050`] : [],
    updated_grids: Array.from({ length: updated }, (_, i) => `TN_${(800 + i * 25).toString().padStart(4,'0')}_7600`),
    duration_seconds: parseFloat((0.001 + (seed % 50) / 1000).toFixed(4)),
  };
}

const INITIAL_EVENTS: SyncEvent[] = Array.from({ length: 8 }, (_, i) => generateSyncEvent(i));

export const StateSyncDashboard: React.FC = () => {
  const [events, setEvents] = useState<SyncEvent[]>(INITIAL_EVENTS);
  const [isLive, setIsLive] = useState(false);
  const [ticker, setTicker] = useState(0);

  useEffect(() => {
    if (!isLive) return;
    const interval = setInterval(() => {
      setTicker(t => {
        const newEvent = generateSyncEvent(0);
        newEvent.sync_id = `live-${Date.now().toString(16).slice(-6)}`;
        newEvent.timestamp = new Date().toISOString();
        setEvents(prev => [newEvent, ...prev.slice(0, 19)]);
        return t + 1;
      });
    }, 4000);
    return () => clearInterval(interval);
  }, [isLive]);

  const latest = events[0];
  const totalUpdated = events.reduce((s, e) => s + e.counts.updated, 0);
  const totalAdded = events.reduce((s, e) => s + e.counts.added, 0);
  const avgDuration = events.reduce((s, e) => s + e.duration_seconds, 0) / events.length;

  return (
    <div className="min-h-screen bg-[#08111F] text-slate-100 p-6 font-sans antialiased">
      {/* Header */}
      <header className="mb-6 flex flex-col md:flex-row md:items-center justify-between border-b border-slate-800 pb-5">
        <div>
          <div className="flex items-center space-x-3 mb-1">
            <span className="px-2.5 py-1 rounded bg-cyan-500/10 text-cyan-400 border border-cyan-500/30 text-xs font-bold uppercase tracking-widest">
              Module 2 – Phase 2.3
            </span>
            <span className="text-xs text-slate-400">State Synchronization Monitor</span>
          </div>
          <h1 className="text-2xl md:text-3xl font-extrabold tracking-tight text-slate-100">
            Digital Twin Synchronization Center
          </h1>
          <p className="text-xs text-slate-400 mt-0.5">
            Incremental State Delta Detection · Version Tracking · Event Audit Trail
          </p>
        </div>
        <div className="mt-4 md:mt-0 flex items-center gap-3">
          <button
            onClick={() => setIsLive(l => !l)}
            className={`px-4 py-2 rounded-lg text-xs font-bold transition-all ${
              isLive
                ? 'bg-emerald-600 text-white shadow-lg shadow-emerald-600/30 animate-pulse'
                : 'bg-slate-800 text-slate-300 hover:bg-slate-700'
            }`}
          >
            {isLive ? '⏹ Stop Live Feed' : '▶ Start Live Feed'}
          </button>
        </div>
      </header>

      {/* Metrics row */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-6">
        {[
          {
            label: 'Last Sync', value: new Date(latest.timestamp).toLocaleTimeString(),
            sub: latest.status, color: 'text-emerald-400'
          },
          {
            label: 'Records Updated', value: totalUpdated.toLocaleString(),
            sub: `${events.length} sync runs`, color: 'text-cyan-400'
          },
          {
            label: 'Grid Cells Added', value: totalAdded,
            sub: 'New observations', color: 'text-indigo-400'
          },
          {
            label: 'Avg Sync Duration', value: `${(avgDuration * 1000).toFixed(1)} ms`,
            sub: 'Incremental mode', color: 'text-slate-100'
          },
        ].map((m, i) => (
          <div key={i} className="bg-[#111C2D] border border-slate-800 rounded-xl p-4 shadow-lg">
            <div className={`text-xl font-bold ${m.color}`}>{m.value}</div>
            <div className="text-xs text-slate-400 mt-0.5">{m.label}</div>
            <div className="text-xs text-slate-500 mt-1">{m.sub}</div>
          </div>
        ))}
      </div>

      {/* Main content */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">

        {/* Event feed */}
        <div className="lg:col-span-2 bg-[#111C2D] rounded-xl border border-slate-800 p-5 shadow-xl">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-sm font-bold text-slate-200">Synchronization Event Audit Trail</h3>
            <span className="text-xs text-slate-400">{events.length} events</span>
          </div>
          <div className="space-y-2 max-h-[440px] overflow-y-auto pr-1">
            {events.map((ev, idx) => (
              <div key={ev.sync_id + idx}
                className={`bg-[#08111F] border rounded-lg p-3 text-xs transition-all ${
                  idx === 0 && isLive
                    ? 'border-cyan-600/60 shadow-cyan-900/30 shadow-md'
                    : 'border-slate-800'
                }`}
              >
                <div className="flex items-center justify-between mb-1.5">
                  <span className="font-mono text-cyan-400 font-bold">{ev.sync_id}</span>
                  <div className="flex items-center gap-2">
                    <span className="text-slate-500">{new Date(ev.timestamp).toLocaleTimeString()}</span>
                    <span className={`px-2 py-0.5 rounded font-bold ${
                      ev.status === 'SUCCESS'
                        ? 'bg-emerald-950 text-emerald-400 border border-emerald-800'
                        : 'bg-red-950 text-red-400 border border-red-800'
                    }`}>{ev.status}</span>
                  </div>
                </div>
                <div className="flex flex-wrap gap-3 text-slate-400">
                  {ev.counts.added > 0 && (
                    <span className="text-indigo-400">+{ev.counts.added} added</span>
                  )}
                  {ev.counts.updated > 0 && (
                    <span className="text-cyan-400">~{ev.counts.updated} updated</span>
                  )}
                  <span className="text-slate-500">{ev.counts.unchanged} unchanged</span>
                  <span className="text-slate-600 ml-auto">{(ev.duration_seconds * 1000).toFixed(1)} ms</span>
                </div>
                {ev.updated_grids.length > 0 && (
                  <div className="mt-1.5 flex flex-wrap gap-1">
                    {ev.updated_grids.slice(0, 4).map(g => (
                      <span key={g} className="px-1.5 py-0.5 bg-slate-800 text-slate-400 rounded font-mono text-xs">{g}</span>
                    ))}
                    {ev.updated_grids.length > 4 && (
                      <span className="text-slate-500">+{ev.updated_grids.length - 4} more</span>
                    )}
                  </div>
                )}
              </div>
            ))}
          </div>
        </div>

        {/* Sidebar: current sync state */}
        <div className="space-y-4">
          {/* Latest sync detail */}
          <div className="bg-[#111C2D] rounded-xl border border-slate-800 p-4 shadow-xl">
            <h3 className="text-sm font-bold text-slate-200 mb-3">Latest Sync Detail</h3>
            <div className="space-y-2.5 text-xs">
              {[
                { label: 'Sync ID', value: latest.sync_id, color: 'text-cyan-400 font-mono' },
                { label: 'Date', value: latest.timestamp.slice(0, 10), color: 'text-slate-200' },
                { label: 'Added', value: `+${latest.counts.added} cells`, color: 'text-indigo-400' },
                { label: 'Updated', value: `~${latest.counts.updated} cells`, color: 'text-cyan-400' },
                { label: 'Unchanged', value: `${latest.counts.unchanged} cells`, color: 'text-slate-400' },
                { label: 'Pending', value: `${latest.counts.pending} cells`, color: 'text-slate-500' },
                { label: 'Duration', value: `${(latest.duration_seconds * 1000).toFixed(2)} ms`, color: 'text-slate-200' },
              ].map((r, i) => (
                <div key={i} className="flex justify-between items-center bg-[#08111F] px-3 py-2 rounded-lg border border-slate-800">
                  <span className="text-slate-400">{r.label}</span>
                  <span className={`font-bold ${r.color}`}>{r.value}</span>
                </div>
              ))}
            </div>
          </div>

          {/* Sync mode info */}
          <div className="bg-[#111C2D] rounded-xl border border-slate-800 p-4 shadow-xl">
            <h3 className="text-sm font-bold text-slate-200 mb-2">Sync Configuration</h3>
            <div className="space-y-1.5 text-xs text-slate-400">
              <div className="flex justify-between"><span>Mode</span><span className="text-cyan-400 font-bold">Incremental</span></div>
              <div className="flex justify-between"><span>Strategy</span><span className="text-slate-200">DB Wins</span></div>
              <div className="flex justify-between"><span>Version Control</span><span className="text-emerald-400">✓ Enabled</span></div>
              <div className="flex justify-between"><span>Pre-sync Backup</span><span className="text-emerald-400">✓ Enabled</span></div>
              <div className="flex justify-between"><span>Rollback Support</span><span className="text-emerald-400">✓ Enabled</span></div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default StateSyncDashboard;
