import React from 'react';

interface VersionEntry {
  version: string;
  timestamp: string;
  changeType: 'major' | 'minor' | 'patch';
  description: string;
  modules: string[];
}

interface VersionHistoryProps {
  versions: VersionEntry[];
}

const CHANGE_BADGE = {
  major: 'bg-red-500/15 border-red-500/30 text-red-400',
  minor: 'bg-amber-500/15 border-amber-500/30 text-amber-400',
  patch: 'bg-cyan-500/15 border-cyan-500/30 text-cyan-400',
};

export const VersionHistory: React.FC<VersionHistoryProps> = ({ versions }) => {
  return (
    <div className="bg-[#111C2D] border border-slate-800 rounded-xl p-5 shadow-xl space-y-4">
      <div>
        <h3 className="text-sm font-bold text-slate-200 uppercase tracking-wider">Repository Version History</h3>
        <p className="text-[10px] text-slate-500 mt-0.5">Semantic versioning lineage for climate intelligence snapshots</p>
      </div>

      <div className="space-y-3 max-h-72 overflow-auto">
        {versions.map((v, i) => (
          <div key={i} className="flex gap-4 bg-[#08111F] border border-slate-800/60 rounded-lg p-3">
            {/* Version tag */}
            <div className="flex flex-col items-center gap-1 min-w-[60px]">
              <span className="font-mono font-bold text-indigo-400 text-xs">{v.version}</span>
              <span className={`text-[8px] px-1.5 py-0.5 rounded border font-bold uppercase ${CHANGE_BADGE[v.changeType]}`}>
                {v.changeType}
              </span>
            </div>

            {/* Details */}
            <div className="flex-1 text-xs space-y-1.5">
              <div className="flex items-center justify-between">
                <span className="text-slate-200 font-semibold">{v.description}</span>
                <span className="text-[9px] text-slate-500 font-mono">{v.timestamp}</span>
              </div>
              <div className="flex flex-wrap gap-1">
                {v.modules.map((m, j) => (
                  <span key={j} className="text-[9px] bg-slate-800/60 border border-slate-700/60 text-slate-400 px-1.5 py-0.5 rounded">
                    {m}
                  </span>
                ))}
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};
export default VersionHistory;
