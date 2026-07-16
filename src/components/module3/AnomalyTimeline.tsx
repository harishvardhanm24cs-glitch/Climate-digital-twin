import React from 'react';

interface TimelineProps {
  lastExecution: string;
}

export const AnomalyTimeline: React.FC<TimelineProps> = ({ lastExecution }) => {
  const events = [
    { time: '02:45 AM', event: 'Anomaly Reports Persisted', desc: 'Saved rainfall_anomalies.json, temperature_anomalies.json' },
    { time: '02:44 AM', event: 'Severity Classes Assigned', desc: 'Assigned Normal, Above Normal semantic tags (status: PASS)' },
    { time: '02:42 AM', event: 'Temperature Deviations Fit', desc: 'Calculated maximum and mean deviations against baseline' },
    { time: '02:40 AM', event: 'Rainfall Z-Scores Calculated', desc: 'Daily, weekly, monthly precipitation z-scores derived' }
  ];

  return (
    <div className="bg-[#111C2D] border border-slate-800 rounded-xl p-5 shadow-xl space-y-4">
      <div>
        <h3 className="text-sm font-bold text-slate-200 uppercase tracking-wider">Anomaly Processing Timeline</h3>
        <p className="text-[10px] text-slate-500">Log of anomaly detection engine triggers</p>
      </div>

      <div className="space-y-4 relative before:absolute before:left-2.5 before:top-2 before:bottom-2 before:w-0.5 before:bg-slate-800">
        {events.map((ev, i) => (
          <div key={i} className="flex gap-4 items-start relative text-xs">
            <span className="w-5 h-5 rounded-full bg-cyan-950 border border-cyan-700/50 flex items-center justify-center text-[8px] text-cyan-400 font-bold z-10">
              ✓
            </span>
            <div>
              <div className="flex items-center gap-2">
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
export default AnomalyTimeline;
