import React from 'react';

interface TimelineProps {
  lastAnalysisTime: string;
  gridCount: number;
}

export const ActivityTimeline: React.FC<TimelineProps> = ({ lastAnalysisTime, gridCount }) => {
  const events = [
    { time: '01:10 AM', event: 'Diagnostics Run Finished', desc: 'Regressed temperature slopes across 30 intervals' },
    { time: '01:08 AM', event: 'Seasonal Stats Computed', desc: 'Winter, Summer, Monsoon observation pools segmented' },
    { time: '01:05 AM', event: 'Regional Grouping Completed', desc: ' तमिलनाडु district observation vectors compiled' },
    { time: '01:02 AM', event: 'Twin state query received', desc: `Loaded ${gridCount} state snapshots from query engine` },
  ];

  return (
    <div className="bg-[#111C2D] border border-slate-800 rounded-xl p-5 shadow-xl space-y-4">
      <div>
        <h4 className="text-xs font-bold text-slate-200 uppercase tracking-wider">⏱ Analysis Activity Timeline</h4>
        <p className="text-[10px] text-slate-500">Log of calculations executed during the last pipeline run</p>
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
export default ActivityTimeline;
