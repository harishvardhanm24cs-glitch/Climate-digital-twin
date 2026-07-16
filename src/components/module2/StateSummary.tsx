import React from 'react';

const stats = [
  { label: 'Average Rainfall', value: '21.4 mm/day', icon: '🌧️', color: 'text-blue-400' },
  { label: 'Max Temperature', value: '34.2 °C', icon: '🌡️', color: 'text-orange-400' },
  { label: 'Min Temperature', value: '24.1 °C', icon: '❄️', color: 'text-cyan-400' },
  { label: 'Spatial Coverage', value: 'Tamil Nadu', icon: '🗺️', color: 'text-emerald-400' },
  { label: 'Current State Date', value: new Date().toISOString().slice(0, 10), icon: '📅', color: 'text-slate-300' },
  { label: 'Grid Status', value: 'CURRENT', icon: '✅', color: 'text-emerald-400' },
];

export const StateSummary: React.FC = () => {
  return (
    <div className="bg-[#111C2D] rounded-xl border border-slate-800 p-5 shadow-xl mb-6">
      <h3 className="text-md font-bold text-slate-100 mb-4">Active Climate State Summary</h3>
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        {stats.map((s, i) => (
          <div key={i} className="bg-[#08111F] rounded-lg border border-slate-800 p-3.5 flex items-center space-x-3">
            <span className="text-2xl">{s.icon}</span>
            <div>
              <div className={`text-sm font-bold ${s.color}`}>{s.value}</div>
              <div className="text-xs text-slate-500 mt-0.5">{s.label}</div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};
