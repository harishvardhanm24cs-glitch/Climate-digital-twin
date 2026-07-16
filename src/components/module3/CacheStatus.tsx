import React from 'react';

interface CacheKey {
  key: string;
  ttlRemaining: number; // in seconds
}

interface CacheStatusProps {
  cacheSize: number;
  cachedKeys: CacheKey[];
  status: 'HEALTHY' | 'MISS' | 'COLD';
}

export const CacheStatus: React.FC<CacheStatusProps> = ({ cacheSize, cachedKeys, status }) => {
  const statusCfg = {
    HEALTHY: { color: 'text-emerald-400', bg: 'bg-emerald-500/10 border-emerald-500/30' },
    MISS:    { color: 'text-amber-400',   bg: 'bg-amber-500/10 border-amber-500/30' },
    COLD:    { color: 'text-slate-400',   bg: 'bg-slate-800/40 border-slate-700/40' },
  };
  const cfg = statusCfg[status];

  return (
    <div className="bg-[#111C2D] border border-slate-800 rounded-xl p-5 shadow-xl space-y-4">
      <div className="flex items-center justify-between">
        <div>
          <h3 className="text-sm font-bold text-slate-200 uppercase tracking-wider">Cache Monitor</h3>
          <p className="text-[10px] text-slate-500 mt-0.5">In-memory repository key store</p>
        </div>
        <div className={`text-[10px] font-bold px-3 py-1 rounded-full border ${cfg.bg} ${cfg.color}`}>
          {status} · {cacheSize} keys
        </div>
      </div>

      {cachedKeys.length === 0 ? (
        <div className="text-center py-8 text-slate-500 text-xs">
          <div className="text-3xl mb-2">🧊</div>
          Cache is cold — no active keys
        </div>
      ) : (
        <div className="space-y-2">
          {cachedKeys.map((k, i) => {
            const pct = Math.min(100, (k.ttlRemaining / 300) * 100);
            return (
              <div key={i} className="bg-[#08111F] border border-slate-850 p-3 rounded-lg">
                <div className="flex items-center justify-between mb-1.5 text-[10px]">
                  <span className="font-mono text-cyan-400 font-bold">{k.key}</span>
                  <span className="text-slate-500">{k.ttlRemaining}s remaining</span>
                </div>
                <div className="w-full bg-slate-800 rounded-full h-1">
                  <div
                    className="h-1 rounded-full bg-cyan-500 transition-all"
                    style={{ width: `${pct}%` }}
                  />
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
};
export default CacheStatus;
