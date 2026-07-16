import React from 'react';

interface QualityProps {
  freshness: number;
  confidence: number;
  completeness: number;
}

export const QualityIndicator: React.FC<QualityProps> = ({
  freshness,
  confidence,
  completeness
}) => {
  const bars = [
    { label: 'Completeness', val: completeness, percent: `${(completeness * 100).toFixed(0)}%`, color: 'bg-emerald-500' },
    { label: 'Freshness', val: freshness, percent: `${(freshness * 100).toFixed(0)}%`, color: 'bg-cyan-500' },
    { label: 'Confidence Coefficient', val: confidence / 100, percent: `${confidence}%`, color: 'bg-indigo-500' }
  ];

  return (
    <div className="bg-[#111C2D] border border-slate-800 rounded-xl p-5 shadow-xl space-y-4">
      <div>
        <h3 className="text-sm font-bold text-slate-200 uppercase tracking-wider">Feature Quality Metrics</h3>
        <p className="text-[10px] text-slate-500">Parameters verifying accuracy and missing ratios</p>
      </div>

      <div className="space-y-3.5">
        {bars.map((b) => (
          <div key={b.label} className="space-y-1.5">
            <div className="flex justify-between text-xs font-semibold">
              <span className="text-slate-350">{b.label}</span>
              <span className="text-slate-200 font-mono">{b.percent}</span>
            </div>
            <div className="w-full bg-[#08111F] rounded-full h-2 overflow-hidden border border-slate-850">
              <div
                style={{ width: b.percent }}
                className={`h-full ${b.color} transition-all duration-500`}
              />
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};
export default QualityIndicator;
