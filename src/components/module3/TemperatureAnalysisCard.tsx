import React from 'react';

interface Stats {
  mean: number;
  median: number;
  max: number;
  min: number;
  variance: number;
  std_dev: number;
}

export const TemperatureAnalysisCard: React.FC<{ stats: Stats }> = ({ stats }) => {
  const metrics = [
    { label: 'Mean Temperature', val: `${stats.mean} °C` },
    { label: 'Median Temperature', val: `${stats.median} °C` },
    { label: 'Maximum Recorded', val: `${stats.max} °C` },
    { label: 'Minimum Recorded', val: `${stats.min} °C` },
    { label: 'Variance (σ²)', val: `${stats.variance}` },
    { label: 'Std Deviation (σ)', val: `${stats.std_dev} °C` },
  ];

  return (
    <div className="bg-[#111C2D] border border-slate-800 rounded-xl p-5 shadow-xl space-y-4">
      <div>
        <div className="flex items-center gap-2">
          <span className="text-lg">🌡️</span>
          <h3 className="text-sm font-bold text-slate-200">Temperature Spatial Distribution</h3>
        </div>
        <p className="text-xs text-slate-500 mt-0.5">Statistical metrics of observed thermal grids</p>
      </div>

      <div className="grid grid-cols-2 gap-3 text-xs">
        {metrics.map((m, i) => (
          <div key={i} className="bg-[#08111F] p-3 rounded-lg border border-slate-850 flex flex-col justify-between">
            <span className="text-slate-500 text-[10px] font-semibold">{m.label}</span>
            <span className="text-sm font-mono font-bold text-rose-400 mt-1">{m.val}</span>
          </div>
        ))}
      </div>
    </div>
  );
};
export default TemperatureAnalysisCard;
