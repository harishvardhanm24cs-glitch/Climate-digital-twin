import React from 'react';

interface ScoreProps {
  scorePct: number;
  gateStatus: 'PASS' | 'FAIL';
}

export const ValidationScore: React.FC<ScoreProps> = ({ scorePct, gateStatus }) => {
  let scoreColor = "text-emerald-400";
  if (scorePct < 80) scoreColor = "text-red-400";
  else if (scorePct < 95) scoreColor = "text-amber-400";

  return (
    <div className="flex items-center space-x-3">
      <div className="flex flex-col">
        <span className="text-xs text-slate-400 uppercase font-semibold">Quality Score</span>
        <span className={`text-xl font-extrabold font-mono ${scoreColor}`}>{scorePct}%</span>
      </div>
      <span className={`px-2.5 py-1 text-xs font-bold rounded-lg border ${
        gateStatus === 'PASS' ? 'bg-emerald-950 text-emerald-400 border-emerald-800' : 'bg-red-950 text-red-400 border-red-800'
      }`}>
        {gateStatus}
      </span>
    </div>
  );
};
