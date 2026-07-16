import React from 'react';

interface HealthProps {
  status: 'HEALTHY' | 'DEGRADED' | 'OFFLINE';
  version: string;
  lastUpdated: string;
  validationStatus: string;
}

export const RepositoryHealth: React.FC<HealthProps> = ({
  status, version, lastUpdated, validationStatus
}) => {
  const statusConfig = {
    HEALTHY:  { color: 'text-emerald-400', bg: 'bg-emerald-500/10 border-emerald-500/30', dot: 'bg-emerald-400', icon: '✓' },
    DEGRADED: { color: 'text-amber-400',   bg: 'bg-amber-500/10 border-amber-500/30',     dot: 'bg-amber-400',   icon: '⚠' },
    OFFLINE:  { color: 'text-red-400',     bg: 'bg-red-500/10 border-red-500/30',         dot: 'bg-red-400',     icon: '✕' },
  };

  const cfg = statusConfig[status];

  return (
    <div className={`rounded-xl border p-5 shadow-xl space-y-4 ${cfg.bg}`}>
      {/* Title row */}
      <div className="flex items-center justify-between">
        <div>
          <p className="text-[10px] text-slate-500 font-bold uppercase tracking-widest mb-0.5">Repository Health</p>
          <h3 className="text-sm font-bold text-slate-200">System Status Monitor</h3>
        </div>
        <div className={`flex items-center gap-1.5 px-3 py-1 rounded-full border text-xs font-bold ${cfg.bg} ${cfg.color}`}>
          <span className={`w-2 h-2 rounded-full ${cfg.dot} animate-pulse`} />
          {status}
        </div>
      </div>

      {/* Metrics grid */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-3 text-xs">
        {[
          { label: 'Schema Version', value: `v${version}`, color: 'text-indigo-400' },
          { label: 'Last Snapshot', value: lastUpdated, color: 'text-slate-200' },
          { label: 'Validation', value: validationStatus, color: validationStatus === 'PASS' ? 'text-emerald-400' : 'text-red-400' },
          { label: 'Cache TTL', value: '5 min', color: 'text-cyan-400' },
        ].map((m, i) => (
          <div key={i} className="bg-[#08111F]/60 p-3 rounded-lg border border-slate-800/60">
            <div className="text-[9px] text-slate-500 font-semibold uppercase tracking-wider mb-1">{m.label}</div>
            <div className={`text-sm font-bold font-mono ${m.color}`}>{m.value}</div>
          </div>
        ))}
      </div>
    </div>
  );
};
export default RepositoryHealth;
