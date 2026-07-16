import React from 'react';

interface SeasonData {
  record_count: number;
  temperature: { mean: number; max: number };
  rainfall: { mean: number; max: number };
  risk: { mean: number };
}

interface SeasonalSummaryProps {
  seasons: Record<string, SeasonData>;
}

export const SeasonalSummary: React.FC<SeasonalSummaryProps> = ({ seasons }) => {
  return (
    <div className="bg-[#111C2D] border border-slate-800 rounded-xl p-5 shadow-xl space-y-4">
      <div>
        <h4 className="text-xs font-bold text-slate-200 uppercase tracking-wider">🗓️ Seasonal Summary & Diagnostic Averages</h4>
        <p className="text-[10px] text-slate-500">Comparing meteorological parameters segmented by season</p>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
        {Object.entries(seasons).map(([name, data]) => (
          <div key={name} className="bg-[#08111F] rounded-lg border border-slate-850 p-4 space-y-3">
            <div className="flex items-center justify-between border-b border-slate-800/80 pb-2">
              <span className="text-xs font-bold text-slate-200">{name} Season</span>
              <span className="text-[9px] text-slate-500 font-mono">{data.record_count} observations</span>
            </div>
            
            <div className="space-y-2 text-[11px] font-mono">
              <div className="flex justify-between">
                <span className="text-slate-500">Mean Temp</span>
                <span className="text-rose-400 font-bold">{data.temperature.mean}°C</span>
              </div>
              <div className="flex justify-between">
                <span className="text-slate-500">Peak Temp</span>
                <span className="text-amber-500">{data.temperature.max}°C</span>
              </div>
              <div className="flex justify-between">
                <span className="text-slate-500">Mean Rainfall</span>
                <span className="text-cyan-400 font-bold">{data.rainfall.mean} mm</span>
              </div>
              <div className="flex justify-between">
                <span className="text-slate-500">Peak Rainfall</span>
                <span className="text-indigo-400">{data.rainfall.max} mm</span>
              </div>
              <div className="flex justify-between pt-1 border-t border-slate-850">
                <span className="text-slate-500">Avg Risk Index</span>
                <span className="text-amber-400 font-bold">{data.risk.mean}</span>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};
export default SeasonalSummary;
