import React from 'react';

interface CardProps {
  totalFeatures: number;
  totalRecords: number;
  missingPercent: number;
  featureQuality: number;
}

export const FeatureCard: React.FC<CardProps> = ({
  totalFeatures,
  totalRecords,
  missingPercent,
  featureQuality
}) => {
  const cards = [
    { label: 'Total Engineered Features', value: totalFeatures.toString(), desc: 'Temporal, climate, rolling, and quality layers', color: 'text-indigo-400' },
    { label: 'Total Records Loaded', value: `${(totalRecords / 1000000).toFixed(2)} M`, desc: 'Diagnostic grid observations', color: 'text-cyan-400' },
    { label: 'Missing / Null Value Ratio', value: `${missingPercent}%`, desc: 'Conforming to strict NaN constraints', color: 'text-emerald-400' },
    { label: 'Dataset Feature Quality', value: `${featureQuality}%`, desc: 'Overall tensor data readiness index', color: 'text-amber-500' }
  ];

  return (
    <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
      {cards.map((c, i) => (
        <div key={i} className="bg-[#111C2D] border border-slate-800 rounded-xl p-4 shadow-lg">
          <span className="text-[10px] text-slate-500 font-bold uppercase tracking-wider block mb-0.5">{c.label}</span>
          <span className={`text-2xl font-black ${c.color} block`}>{c.value}</span>
          <span className="text-[10px] text-slate-400 mt-1 block">{c.desc}</span>
        </div>
      ))}
    </div>
  );
};
export default FeatureCard;
