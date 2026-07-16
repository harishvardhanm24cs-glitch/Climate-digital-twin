import React from 'react';

interface TimelineEvent {
  time: string;
  phase: string;
  event: string;
  status: 'PASS' | 'FAIL' | 'PENDING';
  score?: number;
}

interface ReadinessTimelineProps {
  events: TimelineEvent[];
}

const STATUS_CFG = {
  PASS:    { color: 'text-emerald-400', bg: 'bg-emerald-950 border-emerald-700/50', dot: 'bg-emerald-400', icon: '✓' },
  FAIL:    { color: 'text-red-400',     bg: 'bg-red-950 border-red-700/50',         dot: 'bg-red-400',     icon: '✕' },
  PENDING: { color: 'text-slate-500',   bg: 'bg-slate-900 border-slate-700/50',     dot: 'bg-slate-500',   icon: '…' },
};

export const ReadinessTimeline: React.FC<ReadinessTimelineProps> = ({ events }) => (
  <div className="bg-[#111C2D] border border-slate-800 rounded-xl p-5 shadow-xl space-y-4">
    <div>
      <h3 className="text-sm font-bold text-slate-200 uppercase tracking-wider">Readiness Assessment Timeline</h3>
      <p className="text-[10px] text-slate-500 mt-0.5">Ordered sequence of dimension assessments</p>
    </div>

    <div className="space-y-3 max-h-72 overflow-auto relative before:absolute before:left-[22px] before:top-2 before:bottom-2 before:w-0.5 before:bg-slate-800">
      {events.map((ev, i) => {
        const cfg = STATUS_CFG[ev.status];
        return (
          <div key={i} className="flex gap-4 items-start relative text-xs">
            {/* Status dot */}
            <div className={`w-5 h-5 rounded-full flex items-center justify-center text-[8px] font-black z-10 shrink-0 border ${cfg.bg} ${cfg.color}`}>
              {cfg.icon}
            </div>

            {/* Card */}
            <div className="flex-1 bg-[#08111F]/70 border border-slate-800/50 rounded-lg p-2.5">
              <div className="flex items-center justify-between gap-2">
                <div>
                  <span className="text-[9px] font-bold uppercase tracking-wider text-indigo-400 mr-1.5">{ev.phase}</span>
                  <span className="font-bold text-slate-200">{ev.event}</span>
                </div>
                <div className="flex items-center gap-2 shrink-0">
                  {ev.score !== undefined && (
                    <span className={`font-black font-mono text-sm ${cfg.color}`}>{ev.score}%</span>
                  )}
                  <span className="text-[9px] text-slate-500 font-mono">{ev.time}</span>
                </div>
              </div>
            </div>
          </div>
        );
      })}
    </div>
  </div>
);
export default ReadinessTimeline;
