import React from 'react';

export const SeverityLegend: React.FC = () => {
  const steps = [
    { color: 'bg-blue-600', label: 'Below Normal', desc: 'z < -1.0' },
    { color: 'bg-emerald-600', label: 'Normal', desc: '-0.5 < z < 0.5' },
    { color: 'bg-yellow-500', label: 'Watch', desc: '0.5 < z < 1.0' },
    { color: 'bg-orange-500', label: 'Above Normal', desc: '1.0 < z < 2.0' },
    { color: 'bg-red-600', label: 'Extreme', desc: 'z > 2.0' }
  ];

  return (
    <div className="bg-[#111C2D] border border-slate-800 rounded-xl p-4 shadow-lg space-y-3">
      <div className="text-[10px] text-slate-500 font-bold uppercase tracking-wider">Severity Classification Scale</div>
      <div className="grid grid-cols-5 gap-2 text-center text-[10px] font-mono">
        {steps.map((s, i) => (
          <div key={i} className="flex flex-col items-center gap-1.5 bg-[#08111F] p-2 rounded border border-slate-850">
            <span className={`w-3.5 h-3.5 rounded-full ${s.color}`} />
            <span className="text-slate-200 font-bold text-[9px] leading-tight block">{s.label}</span>
            <span className="text-slate-500 text-[8px]">{s.desc}</span>
          </div>
        ))}
      </div>
    </div>
  );
};
export default SeverityLegend;
