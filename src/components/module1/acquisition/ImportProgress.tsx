import React from 'react';

interface ProgressProps {
  progressPct: number;
  status: string;
}

export const ImportProgress: React.FC<ProgressProps> = ({ progressPct, status }) => {
  let barColor = "bg-slate-600";
  if (status === "Imported" || status === "Completed") barColor = "bg-emerald-500 shadow-emerald-500/50";
  else if (status === "Importing" || status === "Queued") barColor = "bg-amber-500 shadow-amber-500/50 animate-pulse";
  else if (status === "Ready") barColor = "bg-cyan-500 shadow-cyan-500/50";
  else if (status === "Failed") barColor = "bg-red-500 shadow-red-500/50";

  return (
    <div className="w-full bg-slate-800/80 rounded-full h-2.5 overflow-hidden border border-slate-700/50">
      <div 
        className={`h-full rounded-full transition-all duration-500 shadow-md ${barColor}`} 
        style={{ width: `${progressPct}%` }}
      />
    </div>
  );
};
