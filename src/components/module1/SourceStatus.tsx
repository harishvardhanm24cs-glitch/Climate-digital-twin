import React from 'react';

interface StatusProps {
  status: string;
}

export const ConnectionIndicator: React.FC<StatusProps> = ({ status }) => {
  let colorClass = "bg-slate-500 shadow-slate-500/50";
  if (status === "CONNECTED") colorClass = "bg-emerald-500 shadow-emerald-500/50 animate-pulse";
  else if (status === "WAITING") colorClass = "bg-amber-500 shadow-amber-500/50 animate-pulse";
  else if (status === "NOT_CONFIGURED") colorClass = "bg-slate-400";
  else if (status === "FUTURE_INTEGRATION") colorClass = "bg-indigo-400";

  return (
    <span className={`inline-block w-3 h-3 rounded-full shadow-lg ${colorClass}`} aria-label={`Status: ${status}`} />
  );
};

export const SourceStatus: React.FC<StatusProps> = ({ status }) => {
  let label = "Unknown";
  let badgeClass = "bg-slate-800 text-slate-300 border-slate-700";

  if (status === "CONNECTED") {
    label = "🟢 Connected";
    badgeClass = "bg-emerald-950/80 text-emerald-400 border-emerald-800/60";
  } else if (status === "WAITING") {
    label = "🟡 Waiting";
    badgeClass = "bg-amber-950/80 text-amber-400 border-amber-800/60";
  } else if (status === "NOT_CONFIGURED") {
    label = "⚪ Not Configured";
    badgeClass = "bg-slate-900 text-slate-400 border-slate-800";
  } else if (status === "FUTURE_INTEGRATION") {
    label = "⚪ Future Integration";
    badgeClass = "bg-indigo-950/80 text-indigo-300 border-indigo-800/60";
  }

  return (
    <span className={`px-2.5 py-1 text-xs font-semibold rounded-full border ${badgeClass} backdrop-blur-md`}>
      {label}
    </span>
  );
};
