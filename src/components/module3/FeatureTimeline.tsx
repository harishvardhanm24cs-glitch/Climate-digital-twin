import React from 'react';

interface TimelineProps {
  lastExecution: string;
}

export const FeatureTimeline: React.FC<TimelineProps> = ({ lastExecution }) => {
  const events = [
    { time: '01:46 AM', event: 'Feature Datasets Generated', desc: 'Saved ai_ready_dataset.csv and .parquet to persistent store' },
    { time: '01:45 AM', event: 'Validation Pass Compiled', desc: 'feature_validation_report.json written (0 missing values, status: PASS)' },
    { time: '01:44 AM', event: 'Statistics Computed', desc: 'Computed Pearsons correlations and z-scores' },
    { time: '01:42 AM', event: 'Tensors Generated', desc: 'Calculated 42 temporal, spatial, and rolling features' }
  ];

  return (
    <div className="bg-[#111C2D] border border-slate-800 rounded-xl p-5 shadow-xl space-y-4">
      <div>
        <h3 className="text-sm font-bold text-slate-200 uppercase tracking-wider">Pipeline Processing Timeline</h3>
        <p className="text-[10px] text-slate-500">Log of feature extraction executions</p>
      </div>

      <div className="space-y-4 relative before:absolute before:left-2.5 before:top-2 before:bottom-2 before:w-0.5 before:bg-slate-800">
        {events.map((ev, i) => (
          <div key={i} className="flex gap-4 items-start relative text-xs">
            <span className="w-5 h-5 rounded-full bg-indigo-950 border border-indigo-700/50 flex items-center justify-center text-[8px] text-indigo-400 font-bold z-10">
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
export default FeatureTimeline;
