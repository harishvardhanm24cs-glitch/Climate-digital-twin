import React from 'react';

interface CardProps {
  rainfallAnomaly: number;
  tempAnomaly: number;
  regionalAnomalyScore: number;
  severityClass: string;
  lastUpdate: string;
}

export const AnomalyCard: React.FC<CardProps> = ({
  rainfallAnomaly,
  tempAnomaly,
  regionalAnomalyScore,
  severityClass,
  lastUpdate
}) => {
  const cards = [
    { label: 'Rainfall Anomaly', value: `${rainfallAnomaly >= 0 ? '+' : ''}${rainfallAnomaly} mm`, desc: 'Deviation from historical mean', icon: '🌧️', color: 'text-cyan-400' },
    { label: 'Temperature Anomaly', value: `${tempAnomaly >= 0 ? '+' : ''}${tempAnomaly} °C`, desc: 'Deviation from historical mean', icon: '🌡️', color: 'text-rose-500' },
    { label: 'Anomaly Severity', value: severityClass, desc: `Score coefficient: ${regionalAnomalyScore}`, icon: '⚠️', color: 'text-amber-500' }
  ];

  return (
    <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
      {cards.map((c, i) => (
        <div key={i} className="bg-[#111C2D] border border-slate-800 rounded-xl p-4 shadow-lg flex items-center justify-between">
          <div>
            <span className="text-[10px] text-slate-500 font-bold uppercase tracking-wider block mb-0.5">{c.label}</span>
            <span className={`text-xl font-black ${c.color}`}>{c.value}</span>
            <span className="text-[10px] text-slate-400 mt-1 block">{c.desc} · Refreshed: {lastUpdate}</span>
          </div>
          <span className="text-2xl">{c.icon}</span>
        </div>
      ))}
    </div>
  );
};
export default AnomalyCard;
