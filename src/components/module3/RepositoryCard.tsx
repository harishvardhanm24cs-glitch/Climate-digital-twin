import React from 'react';

interface RepositoryCardProps {
  title: string;
  phase: string;
  icon: string;
  fileCount: number;
  status: 'READY' | 'LOADING' | 'UNAVAILABLE';
  lastLoaded: string;
  queryCount: number;
  color: 'cyan' | 'indigo' | 'amber' | 'rose';
  onClick?: () => void;
  active?: boolean;
}

const COLOR_MAP = {
  cyan:   { badge: 'bg-cyan-500/10 border-cyan-500/30 text-cyan-400',   glow: 'border-cyan-500/40' },
  indigo: { badge: 'bg-indigo-500/10 border-indigo-500/30 text-indigo-400', glow: 'border-indigo-500/40' },
  amber:  { badge: 'bg-amber-500/10 border-amber-500/30 text-amber-400', glow: 'border-amber-500/40' },
  rose:   { badge: 'bg-rose-500/10 border-rose-500/30 text-rose-400',   glow: 'border-rose-500/40' },
};

export const RepositoryCard: React.FC<RepositoryCardProps> = ({
  title, phase, icon, fileCount, status, lastLoaded, queryCount, color, onClick, active
}) => {
  const c = COLOR_MAP[color];

  return (
    <button
      onClick={onClick}
      className={`w-full text-left bg-[#111C2D] rounded-xl border p-5 shadow-xl transition-all hover:scale-[1.01] hover:shadow-2xl ${
        active ? c.glow + ' border-2' : 'border-slate-800'
      }`}
      aria-label={`${title} repository card`}
    >
      <div className="flex items-start justify-between mb-3">
        <div className="flex items-center gap-2">
          <span className="text-xl">{icon}</span>
          <div>
            <h4 className="text-xs font-bold text-slate-200 leading-tight">{title}</h4>
            <span className={`text-[9px] font-bold uppercase tracking-wider px-1.5 py-0.5 rounded border ${c.badge}`}>{phase}</span>
          </div>
        </div>
        <span className={`text-[10px] font-bold px-2 py-0.5 rounded-full border ${
          status === 'READY' ? 'bg-emerald-500/10 border-emerald-500/30 text-emerald-400' :
          status === 'LOADING' ? 'bg-amber-500/10 border-amber-500/30 text-amber-400' :
          'bg-red-500/10 border-red-500/30 text-red-400'
        }`}>
          {status}
        </span>
      </div>

      <div className="grid grid-cols-3 gap-2 text-center text-[10px]">
        <div className="bg-[#08111F] p-2 rounded-lg border border-slate-850">
          <div className="text-slate-500 text-[8px] uppercase">Files</div>
          <div className="font-bold text-slate-200 font-mono">{fileCount}</div>
        </div>
        <div className="bg-[#08111F] p-2 rounded-lg border border-slate-850">
          <div className="text-slate-500 text-[8px] uppercase">Queries</div>
          <div className="font-bold text-slate-200 font-mono">{queryCount}</div>
        </div>
        <div className="bg-[#08111F] p-2 rounded-lg border border-slate-850">
          <div className="text-slate-500 text-[8px] uppercase">Loaded</div>
          <div className="font-bold text-slate-200 font-mono truncate">{lastLoaded}</div>
        </div>
      </div>
    </button>
  );
};
export default RepositoryCard;
