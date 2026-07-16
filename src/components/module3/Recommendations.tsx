import React from 'react';

interface Recommendation {
  priority: 'CRITICAL' | 'WARNING' | 'REVIEW' | 'OK';
  dimension: string;
  issue: string;
  action: string;
}

interface RecommendationsProps {
  items: Recommendation[];
}

const PRIORITY_CFG = {
  CRITICAL: { bg: 'bg-red-500/10 border-red-500/30',     icon: '🔴', label: 'text-red-400',     dot: 'bg-red-500'     },
  WARNING:  { bg: 'bg-amber-500/10 border-amber-500/30', icon: '🟡', label: 'text-amber-400',   dot: 'bg-amber-500'   },
  REVIEW:   { bg: 'bg-blue-500/10 border-blue-500/30',   icon: '🔵', label: 'text-blue-400',    dot: 'bg-blue-500'    },
  OK:       { bg: 'bg-emerald-500/10 border-emerald-500/30', icon: '🟢', label: 'text-emerald-400', dot: 'bg-emerald-500' },
};

const PRIORITY_ORDER = ['CRITICAL', 'WARNING', 'REVIEW', 'OK'];

export const Recommendations: React.FC<RecommendationsProps> = ({ items }) => {
  const sorted = [...items].sort(
    (a, b) => PRIORITY_ORDER.indexOf(a.priority) - PRIORITY_ORDER.indexOf(b.priority)
  );

  const criticalCount = items.filter(i => i.priority === 'CRITICAL').length;
  const warningCount  = items.filter(i => i.priority === 'WARNING').length;

  return (
    <div className="bg-[#111C2D] border border-slate-800 rounded-xl p-5 shadow-xl space-y-4">
      <div className="flex items-center justify-between flex-wrap gap-2">
        <div>
          <p className="text-[10px] text-slate-500 font-bold uppercase tracking-widest">AI Readiness Recommendations</p>
          <h3 className="text-sm font-bold text-slate-200">Corrective Action Guidance</h3>
        </div>
        <div className="flex gap-2">
          {criticalCount > 0 && (
            <span className="text-[10px] font-bold px-2 py-0.5 rounded-full bg-red-500/10 border border-red-500/30 text-red-400">
              {criticalCount} Critical
            </span>
          )}
          {warningCount > 0 && (
            <span className="text-[10px] font-bold px-2 py-0.5 rounded-full bg-amber-500/10 border border-amber-500/30 text-amber-400">
              {warningCount} Warning
            </span>
          )}
          {criticalCount === 0 && warningCount === 0 && (
            <span className="text-[10px] font-bold px-2 py-0.5 rounded-full bg-emerald-500/10 border border-emerald-500/30 text-emerald-400">
              ✓ All Clear
            </span>
          )}
        </div>
      </div>

      <div className="space-y-3 max-h-80 overflow-auto">
        {sorted.map((rec, i) => {
          const cfg = PRIORITY_CFG[rec.priority];
          return (
            <div key={i} className={`rounded-lg border p-4 space-y-2 ${cfg.bg}`}>
              {/* Header row */}
              <div className="flex items-center justify-between text-xs">
                <div className="flex items-center gap-2">
                  <span>{cfg.icon}</span>
                  <span className={`font-black uppercase tracking-wide ${cfg.label}`}>{rec.priority}</span>
                  <span className="text-slate-400 font-semibold">— {rec.dimension}</span>
                </div>
              </div>
              {/* Issue */}
              <p className="text-[11px] text-slate-300">
                <span className="font-bold text-slate-100">Issue: </span>{rec.issue}
              </p>
              {/* Action */}
              <div className="flex items-start gap-1.5">
                <span className="text-cyan-400 text-xs mt-0.5">→</span>
                <p className="text-[11px] text-cyan-300">{rec.action}</p>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
};
export default Recommendations;
