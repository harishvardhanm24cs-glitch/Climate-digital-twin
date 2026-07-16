import React from 'react';

interface RainProps {
  dailyRain: number;
  r7: number;
  r30: number;
  intensity: number;
  cwd: number;
  cdd: number;
}

export const RainfallIndices: React.FC<RainProps> = ({
  dailyRain,
  r7,
  r30,
  intensity,
  cwd,
  cdd
}) => {
  const metrics = [
    { label: 'Observed Daily Rain', val: `${dailyRain} mm` },
    { label: '7-Day Rolling Mean', val: `${r7} mm` },
    { label: '30-Day Rolling Mean', val: `${r30} mm` },
    { label: 'Precipitation Intensity', val: `${intensity} mm/wet-day` },
    { label: 'Consecutive Wet Days (CWD)', val: `${cwd} Days`, highlighted: true, color: 'text-cyan-400' },
    { label: 'Consecutive Dry Days (CDD)', val: `${cdd} Days`, highlighted: true, color: 'text-amber-500' }
  ];

  return (
    <div className="bg-[#111C2D] border border-slate-800 rounded-xl p-5 shadow-xl space-y-4">
      <div>
        <div className="flex items-center gap-2">
          <span className="text-lg">🌧️</span>
          <h3 className="text-sm font-bold text-slate-200">Precipitation Index Diagnostic</h3>
        </div>
        <p className="text-xs text-slate-500 mt-0.5">Calculated streak indicators and rolling averages</p>
      </div>

      <div className="grid grid-cols-2 gap-3 text-xs">
        {metrics.map((m, i) => (
          <div key={i} className="bg-[#08111F] p-3 rounded-lg border border-slate-850 flex flex-col justify-between">
            <span className="text-slate-550 text-[10px] font-semibold">{m.label}</span>
            <span className={`text-sm font-mono font-bold mt-1 ${m.color || 'text-slate-200'}`}>
              {m.val}
            </span>
          </div>
        ))}
      </div>
    </div>
  );
};
export default RainfallIndices;
