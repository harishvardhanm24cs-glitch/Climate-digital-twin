import React from 'react';

interface TempProps {
  meanTemp: number;
  tempRange: number;
  maxTemp: number;
  minTemp: number;
  stability: number;
}

export const TemperatureIndices: React.FC<TempProps> = ({
  meanTemp,
  tempRange,
  maxTemp,
  minTemp,
  stability
}) => {
  const metrics = [
    { label: 'Daily Mean Temperature', val: `${meanTemp} °C` },
    { label: 'Observed Range (Max-Min)', val: `${tempRange} °C` },
    { label: 'Maximum Temp Limit', val: `${maxTemp} °C` },
    { label: 'Minimum Temp Limit', val: `${minTemp} °C` },
    { label: 'Temperature Stability Quotient', val: stability.toFixed(2), highlighted: true, color: 'text-indigo-400' }
  ];

  return (
    <div className="bg-[#111C2D] border border-slate-800 rounded-xl p-5 shadow-xl space-y-4">
      <div>
        <div className="flex items-center gap-2">
          <span className="text-lg">🌡️</span>
          <h3 className="text-sm font-bold text-slate-200">Thermal Index Diagnostic</h3>
        </div>
        <p className="text-xs text-slate-500 mt-0.5">Calculated standard limits and stability quotients</p>
      </div>

      <div className="grid grid-cols-2 gap-3 text-xs">
        {metrics.map((m, i) => (
          <div key={i} className={`bg-[#08111F] p-3 rounded-lg border border-slate-850 flex flex-col justify-between ${
            i === 4 ? 'col-span-2' : ''
          }`}>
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
export default TemperatureIndices;
