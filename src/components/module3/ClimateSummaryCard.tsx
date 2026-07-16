import React from 'react';

interface SummaryProps {
  avgRainfall: number;
  avgTemp: number;
  maxTemp: number;
  minTemp: number;
  lastUpdate: string;
}

export const ClimateSummaryCard: React.FC<SummaryProps> = ({
  avgRainfall,
  avgTemp,
  maxTemp,
  minTemp,
  lastUpdate
}) => {
  const cards = [
    { label: 'Average Rainfall', value: `${avgRainfall} mm`, icon: '🌧️', color: 'text-cyan-400' },
    { label: 'Average Temperature', value: `${avgTemp} °C`, icon: '🌡️', color: 'text-rose-500' },
    { label: 'Maximum Temp', value: `${maxTemp} °C`, icon: '🔥', color: 'text-amber-500' },
    { label: 'Minimum Temp', value: `${minTemp} °C`, icon: '❄️', color: 'text-sky-400' },
  ];

  return (
    <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
      {cards.map((c, i) => (
        <div key={i} className="bg-[#111C2D] border border-slate-800 rounded-xl p-4 shadow-lg flex items-center justify-between">
          <div>
            <span className="text-[10px] text-slate-500 uppercase tracking-wider font-semibold block mb-0.5">{c.label}</span>
            <span className={`text-xl font-black ${c.color}`}>{c.value}</span>
            <span className="text-[9px] text-slate-650 block mt-1">Refreshed: {lastUpdate}</span>
          </div>
          <span className="text-2xl">{c.icon}</span>
        </div>
      ))}
    </div>
  );
};
export default ClimateSummaryCard;
