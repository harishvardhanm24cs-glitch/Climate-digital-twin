import React, { useState, useEffect, useCallback } from 'react';

// ─────────────────────────────────────────────────
// Types
// ─────────────────────────────────────────────────
interface SyncRecord {
  sync_id: string;
  timestamp: string;
  date: string;
  status: 'SUCCESS' | 'FAILED';
  added: number;
  updated: number;
  unchanged: number;
  removed: number;
  duration_seconds: number;
  added_grids: string[];
  updated_grids: string[];
  error?: string;
}

// ─────────────────────────────────────────────────
// Seed data helpers
// ─────────────────────────────────────────────────
const lcg = (seed: number) => ((seed * 1664525 + 1013904223) >>> 0);

function makeSyncRecord(index: number, live = false): SyncRecord {
  const seed = lcg(index * 7 + 31);
  const updated = 1 + (seed % 4);
  const added = index === 0 ? 1 : 0;
  const removed = 0;
  const unchanged = 5 - updated - added;
  const durationMs = 0.3 + (seed % 80) / 100;
  const grids = ['TN_0800_7600','TN_0825_7625','TN_1100_7800','TN_1325_8025','TN_1350_8050'];

  return {
    sync_id: `${live ? 'live' : 'hist'}-${(seed % 0xffff).toString(16).padStart(4,'0')}`,
    timestamp: new Date(Date.now() - index * 185_000).toISOString(),
    date: new Date(Date.now() - index * 185_000).toISOString().slice(0, 10),
    status: 'SUCCESS',
    added,
    updated,
    unchanged: Math.max(unchanged, 0),
    removed,
    duration_seconds: parseFloat((durationMs / 1000).toFixed(6)),
    added_grids: added > 0 ? ['TN_1350_8050'] : [],
    updated_grids: grids.slice(0, updated),
  };
}

const SEED_RECORDS: SyncRecord[] = Array.from({ length: 12 }, (_, i) => makeSyncRecord(i));

// ─────────────────────────────────────────────────
// Sub-components
// ─────────────────────────────────────────────────
const StatusBadge: React.FC<{ status: SyncRecord['status'] }> = ({ status }) => (
  <span className={`px-2 py-0.5 rounded text-xs font-bold border ${
    status === 'SUCCESS'
      ? 'bg-emerald-950 text-emerald-400 border-emerald-800'
      : 'bg-red-950 text-red-400 border-red-800'
  }`}>{status}</span>
);

// ─────────────────────────────────────────────────
// Main dashboard
// ─────────────────────────────────────────────────
export const SynchronizationDashboard: React.FC = () => {
  const [records, setRecords] = useState<SyncRecord[]>(SEED_RECORDS);
  const [isLive, setIsLive] = useState(false);
  const [selected, setSelected] = useState<SyncRecord | null>(SEED_RECORDS[0]);
  const [liveCount, setLiveCount] = useState(0);

  // Live feed ticker
  useEffect(() => {
    if (!isLive) return;
    const id = setInterval(() => {
      setLiveCount(c => {
        const rec = makeSyncRecord(0, true);
        rec.sync_id = `live-${Date.now().toString(16).slice(-6)}`;
        rec.timestamp = new Date().toISOString();
        setRecords(prev => [rec, ...prev.slice(0, 29)]);
        setSelected(rec);
        return c + 1;
      });
    }, 4500);
    return () => clearInterval(id);
  }, [isLive]);

  // Aggregates
  const latest = records[0];
  const successCount = records.filter(r => r.status === 'SUCCESS').length;
  const totalUpdated = records.reduce((s, r) => s + r.updated, 0);
  const avgDurMs = records.reduce((s, r) => s + r.duration_seconds, 0) / records.length * 1000;

  const runSync = useCallback(() => {
    const rec = makeSyncRecord(0, true);
    rec.sync_id = `manual-${Date.now().toString(16).slice(-6)}`;
    rec.timestamp = new Date().toISOString();
    setRecords(prev => [rec, ...prev.slice(0, 29)]);
    setSelected(rec);
  }, []);

  return (
    <div className="min-h-screen bg-[#08111F] text-slate-100 p-6 font-sans antialiased">

      {/* ── Header ── */}
      <header className="mb-6 flex flex-col md:flex-row md:items-center justify-between border-b border-slate-800 pb-5 gap-4">
        <div>
          <div className="flex items-center gap-3 mb-1">
            <span className="px-2.5 py-1 rounded bg-cyan-500/10 text-cyan-400 border border-cyan-500/30 text-xs font-bold uppercase tracking-widest">
              Module 2 – Phase 2.3
            </span>
            <span className="text-xs text-slate-400">State Synchronization</span>
          </div>
          <h1 className="text-2xl md:text-3xl font-extrabold tracking-tight text-slate-100">
            Digital Twin Synchronization Center
          </h1>
          <p className="text-xs text-slate-400 mt-0.5">
            Incremental Δ-detection · Version tracking · Audit trail ·{' '}
            <span className="text-cyan-400 font-semibold">ChangeDetector + SynchronizationHistory</span>
          </p>
        </div>
        <div className="flex gap-2 flex-wrap">
          <button
            id="btn-run-sync"
            onClick={runSync}
            className="px-4 py-2 rounded-lg bg-cyan-700 hover:bg-cyan-600 text-white text-xs font-bold transition-all shadow-lg"
          >
            ▶ Run Sync Now
          </button>
          <button
            id="btn-toggle-live"
            onClick={() => setIsLive(l => !l)}
            className={`px-4 py-2 rounded-lg text-xs font-bold transition-all ${
              isLive
                ? 'bg-emerald-700 text-white shadow-lg shadow-emerald-800/40 animate-pulse'
                : 'bg-slate-800 text-slate-300 hover:bg-slate-700'
            }`}
          >
            {isLive ? `⏹ Stop Feed (${liveCount})` : '⟳ Auto Feed'}
          </button>
        </div>
      </header>

      {/* ── KPI row ── */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-6">
        {[
          {
            label: 'Last Synchronization',
            value: new Date(latest.timestamp).toLocaleTimeString(),
            sub: latest.date,
            color: 'text-slate-100',
            icon: '🕐',
          },
          {
            label: 'Updated Grid Count',
            value: totalUpdated.toLocaleString(),
            sub: `${records.length} sync runs`,
            color: 'text-cyan-400',
            icon: '🔄',
          },
          {
            label: 'Avg Sync Duration',
            value: `${avgDurMs.toFixed(2)} ms`,
            sub: 'Incremental mode',
            color: 'text-indigo-400',
            icon: '⏱',
          },
          {
            label: 'Success Rate',
            value: `${Math.round(successCount / records.length * 100)}%`,
            sub: `${successCount}/${records.length} successful`,
            color: 'text-emerald-400',
            icon: '✅',
          },
        ].map((m, i) => (
          <div key={i} className="bg-[#111C2D] border border-slate-800 rounded-xl p-4 shadow-lg">
            <div className="text-lg mb-0.5">{m.icon}</div>
            <div className={`text-xl font-bold ${m.color}`}>{m.value}</div>
            <div className="text-xs text-slate-400 font-medium mt-0.5">{m.label}</div>
            <div className="text-xs text-slate-500 mt-0.5">{m.sub}</div>
          </div>
        ))}
      </div>

      {/* ── Body ── */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">

        {/* History table */}
        <div className="lg:col-span-2 bg-[#111C2D] rounded-xl border border-slate-800 p-5 shadow-xl">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-sm font-bold text-slate-200">Synchronization History</h3>
            <span className="text-xs text-slate-500">{records.length} records</span>
          </div>
          <div className="overflow-auto max-h-[460px]">
            <table className="w-full text-xs text-left">
              <thead className="bg-[#08111F] text-slate-400 font-semibold border-b border-slate-800 sticky top-0">
                <tr>
                  <th className="p-2.5">Sync ID</th>
                  <th className="p-2.5">Time</th>
                  <th className="p-2.5 text-center">+Add</th>
                  <th className="p-2.5 text-center">~Upd</th>
                  <th className="p-2.5 text-center">—Same</th>
                  <th className="p-2.5 text-right">Duration</th>
                  <th className="p-2.5">Status</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/50">
                {records.map((r) => (
                  <tr
                    key={r.sync_id}
                    onClick={() => setSelected(r)}
                    className={`cursor-pointer transition-colors hover:bg-[#16253A]/50 ${
                      selected?.sync_id === r.sync_id ? 'bg-[#16253A]/70 border-l-2 border-cyan-500' : ''
                    }`}
                  >
                    <td className="p-2.5 font-mono text-cyan-400 font-bold">{r.sync_id}</td>
                    <td className="p-2.5 text-slate-400">{new Date(r.timestamp).toLocaleTimeString()}</td>
                    <td className="p-2.5 text-center text-indigo-400 font-bold">{r.added > 0 ? `+${r.added}` : '—'}</td>
                    <td className="p-2.5 text-center text-cyan-400 font-bold">{r.updated}</td>
                    <td className="p-2.5 text-center text-slate-500">{r.unchanged}</td>
                    <td className="p-2.5 text-right text-slate-400">{(r.duration_seconds * 1000).toFixed(2)} ms</td>
                    <td className="p-2.5"><StatusBadge status={r.status} /></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>

        {/* Sidebar */}
        <div className="space-y-4">

          {/* Selected record detail */}
          {selected && (
            <div className="bg-[#111C2D] rounded-xl border border-slate-800 p-4 shadow-xl">
              <h3 className="text-sm font-bold text-slate-200 mb-3 flex items-center gap-2">
                <span className="w-2 h-2 rounded-full bg-cyan-400 animate-pulse" />
                Sync Detail
              </h3>
              <div className="space-y-2 text-xs">
                {[
                  { label: 'Sync ID', value: selected.sync_id, cls: 'text-cyan-400 font-mono font-bold' },
                  { label: 'Date', value: selected.date, cls: 'text-slate-200' },
                  { label: 'Status', value: selected.status, cls: selected.status === 'SUCCESS' ? 'text-emerald-400 font-bold' : 'text-red-400 font-bold' },
                  { label: 'Added', value: `+${selected.added} cells`, cls: 'text-indigo-400' },
                  { label: 'Updated', value: `~${selected.updated} cells`, cls: 'text-cyan-400' },
                  { label: 'Unchanged', value: `${selected.unchanged} cells`, cls: 'text-slate-400' },
                  { label: 'Removed', value: `${selected.removed} cells`, cls: 'text-slate-500' },
                  { label: 'Duration', value: `${(selected.duration_seconds * 1000).toFixed(3)} ms`, cls: 'text-slate-200' },
                ].map((row, i) => (
                  <div key={i} className="flex justify-between items-center bg-[#08111F] px-3 py-2 rounded-lg border border-slate-800">
                    <span className="text-slate-400">{row.label}</span>
                    <span className={row.cls}>{row.value}</span>
                  </div>
                ))}

                {selected.updated_grids.length > 0 && (
                  <div className="mt-1">
                    <div className="text-slate-400 mb-1.5">Updated Grids</div>
                    <div className="flex flex-wrap gap-1">
                      {selected.updated_grids.map(g => (
                        <span key={g} className="px-1.5 py-0.5 bg-slate-800 text-cyan-400 rounded font-mono text-xs">{g}</span>
                      ))}
                    </div>
                  </div>
                )}

                {selected.added_grids.length > 0 && (
                  <div className="mt-1">
                    <div className="text-slate-400 mb-1.5">Added Grids</div>
                    <div className="flex flex-wrap gap-1">
                      {selected.added_grids.map(g => (
                        <span key={g} className="px-1.5 py-0.5 bg-indigo-950 text-indigo-400 rounded font-mono text-xs border border-indigo-800">{g}</span>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            </div>
          )}

          {/* Configuration */}
          <div className="bg-[#111C2D] rounded-xl border border-slate-800 p-4 shadow-xl">
            <h3 className="text-sm font-bold text-slate-200 mb-3">Engine Configuration</h3>
            <div className="space-y-1.5 text-xs">
              {[
                { k: 'Change Detector', v: 'ChangeDetector v2.3', c: 'text-cyan-400' },
                { k: 'History Store', v: 'SynchronizationHistory', c: 'text-cyan-400' },
                { k: 'Sync Mode', v: 'Incremental Δ-only', c: 'text-slate-200' },
                { k: 'Conflict Strategy', v: 'DB Wins', c: 'text-slate-200' },
                { k: 'Version Control', v: '✓ Enabled', c: 'text-emerald-400' },
                { k: 'Pre-sync Backup', v: '✓ Enabled', c: 'text-emerald-400' },
                { k: 'Rollback', v: '✓ Supported', c: 'text-emerald-400' },
              ].map((row, i) => (
                <div key={i} className="flex justify-between">
                  <span className="text-slate-400">{row.k}</span>
                  <span className={`font-bold ${row.c}`}>{row.v}</span>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default SynchronizationDashboard;
