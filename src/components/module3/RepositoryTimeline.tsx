import React from 'react';

export const RepositoryTimeline: React.FC = () => {
  const events = [
    { time: '03:09 AM', event: 'Repository Health Report Generated', desc: 'repository_health.json persisted. Status: HEALTHY' },
    { time: '03:08 AM', event: 'Repository Snapshot Built', desc: 'All M3 products consolidated. Version v1.0.0 snapshot sealed' },
    { time: '03:07 AM', event: 'Anomaly Products Loaded', desc: 'Loaded rainfall_anomalies.json, district_anomalies.json' },
    { time: '03:06 AM', event: 'Indices Products Loaded', desc: 'Loaded climate_indices.json, temperature_indices.json' },
    { time: '03:05 AM', event: 'Feature Store Loaded', desc: 'Loaded temporal_features.json, spatial_features.json' },
    { time: '03:04 AM', event: 'Analysis Products Loaded', desc: 'Loaded regional_analysis.json, trend_analysis.json' },
  ];

  return (
    <div className="bg-[#111C2D] border border-slate-800 rounded-xl p-5 shadow-xl space-y-4">
      <div>
        <h3 className="text-sm font-bold text-slate-200 uppercase tracking-wider">Repository Activity Timeline</h3>
        <p className="text-[10px] text-slate-500 mt-0.5">Ordered log of repository build and load events</p>
      </div>

      <div className="space-y-3 max-h-64 overflow-auto relative before:absolute before:left-2.5 before:top-2 before:bottom-2 before:w-0.5 before:bg-slate-800">
        {events.map((ev, i) => (
          <div key={i} className="flex gap-3 items-start relative text-xs">
            <span className="w-5 h-5 rounded-full bg-indigo-950 border border-indigo-700/50 flex items-center justify-center text-[8px] text-indigo-400 font-bold z-10 shrink-0">
              ✓
            </span>
            <div className="bg-[#08111F]/60 border border-slate-800/50 rounded-lg p-2.5 flex-1">
              <div className="flex items-center justify-between">
                <span className="font-bold text-slate-200">{ev.event}</span>
                <span className="text-[9px] font-mono text-slate-500">{ev.time}</span>
              </div>
              <p className="text-[10px] text-slate-400 mt-0.5">{ev.desc}</p>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};
export default RepositoryTimeline;
