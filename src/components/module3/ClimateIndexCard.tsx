import React from 'react';

interface CardProps {
  rainfallIndex: number; // cumulative average rain
  heatStressCount: number; // days exceeding 35C
  drynessIndex: number; // dryness coefficient
  lastUpdate: string;
}

export const ClimateIndexCard: React.FC<CardProps> = ({
  rainfallIndex,
  heatStressCount,
  drynessIndex,
  lastUpdate
}) => {
  const cards = [
    { label: 'Cumulative Rainfall Index', value: `${rainfallIndex} mm`, desc: 'Average total precipitation', icon: '🌧️', color: 'text-cyan-400' },
    { label: 'Heat Stress Indicator', value: `${heatStressCount} Days`, desc: 'Exceeding 35°C threshold', icon: '🔥', color: 'text-amber-500' },
    { label: 'Dryness Index Score', value: drynessIndex.toFixed(2), desc: 'Baseline soil dry coefficient', icon: '🏜️', color: 'text-orange-400' }
  ];

  return (
    <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
      {cards.map((c, i) => (
        <div key={i} className="bg-[#111C2D] border border-slate-800 rounded-xl p-4 shadow-lg flex items-center justify-between">
          <div>
            <span className="text-[10px] text-slate-500 font-bold uppercase tracking-wider block mb-0.5">{c.label}</span>
            <span className={`text-2xl font-black ${c.color}`}>{c.value}</span>
            <span className="text-[10px] text-slate-400 mt-1 block">{c.desc} · Refreshed: {lastUpdate}</span>
          </div>
          <span className="text-2xl">{c.icon}</span>
        </div>
      ))}
    </div>
  );
};
export default ClimateIndexCard;
