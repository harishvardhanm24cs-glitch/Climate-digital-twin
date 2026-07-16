import React from 'react';

interface TemporalCoverageProps {
  score: number;
  freshnessOk: boolean;
  lineagePresent: boolean;
  snapshotAgeSeconds: number | null;
  issues: string[];
  status: string;
}

export const TemporalCoverage: React.FC<TemporalCoverageProps> = ({
  score, freshnessOk, lineagePresent, snapshotAgeSeconds, issues, status
}) => {
  const ageMinutes = snapshotAgeSeconds != null ? Math.round(snapshotAgeSeconds / 60) : null;
  const ageLabel   = ageMinutes != null
    ? ageMinutes < 60 ? `${ageMinutes} min ago` : `${Math.round(ageMinutes / 60)} hr ago`
    : 'Unknown';

  const checks = [
    { label: 'Snapshot Freshness (< 24 h)', ok: freshnessOk, detail: ageLabel },
    { label: 'Historical Lineage Present',  ok: lineagePresent, detail: lineagePresent ? 'Verified' : 'Absent' },
  ];

  return (
    <div className="bg-[#111C2D] border border-slate-800 rounded-xl p-5 shadow-xl space-y-4">
      <div className="flex items-center justify-between">
        <div>
          <p className="text-[10px] text-slate-500 font-bold uppercase tracking-widest">Temporal Coverage</p>
          <h3 className="text-sm font-bold text-slate-200">Time Continuity & Freshness</h3>
        </div>
        <div className="text-right">
          <div className={`text-2xl font-black font-mono ${score >= 80 ? 'text-emerald-400' : 'text-amber-400'}`}>
            {score}%
          </div>
          <div className="text-[9px] text-slate-500 uppercase">{status}</div>
        </div>
      </div>

      {/* Progress bar */}
      <div className="w-full bg-slate-800 rounded-full h-2">
        <div
          className={`h-2 rounded-full transition-all duration-700 ${score >= 80 ? 'bg-emerald-500' : score >= 60 ? 'bg-amber-500' : 'bg-red-500'}`}
          style={{ width: `${score}%` }}
        />
      </div>

      {/* Checks */}
      <div className="space-y-2">
        {checks.map((c, i) => (
          <div key={i} className={`flex items-center justify-between p-2.5 rounded-lg border text-xs ${
            c.ok ? 'bg-emerald-500/5 border-emerald-500/20' : 'bg-amber-500/5 border-amber-500/20'
          }`}>
            <div className="flex items-center gap-2">
              <span className={`text-sm font-black ${c.ok ? 'text-emerald-400' : 'text-amber-400'}`}>
                {c.ok ? '✓' : '⚠'}
              </span>
              <span className="text-slate-300 font-semibold">{c.label}</span>
            </div>
            <span className={`font-mono text-[10px] ${c.ok ? 'text-emerald-400' : 'text-amber-400'}`}>
              {c.detail}
            </span>
          </div>
        ))}
      </div>

      {/* Issues */}
      {issues.length > 0 && (
        <div className="space-y-1">
          {issues.map((issue, i) => (
            <div key={i} className="text-[10px] text-amber-400 bg-amber-500/5 border border-amber-500/20 rounded-lg p-2">
              ⚠ {issue}
            </div>
          ))}
        </div>
      )}
    </div>
  );
};
export default TemporalCoverage;
