import React from 'react';

interface ProcessingProps {
  status: 'IDLE' | 'PROCESSING' | 'SUCCESS' | 'FAIL';
  onTrigger: () => void;
}

export const ProcessingStatus: React.FC<ProcessingProps> = ({ status, onTrigger }) => {
  const getStatusColor = () => {
    switch (status) {
      case 'SUCCESS': return 'text-emerald-400 border-emerald-800/80 bg-emerald-950/20';
      case 'PROCESSING': return 'text-cyan-400 border-cyan-800/80 bg-cyan-950/20 animate-pulse';
      case 'FAIL': return 'text-rose-400 border-rose-800/80 bg-rose-950/20';
      default: return 'text-slate-400 border-slate-700 bg-slate-900/40';
    }
  };

  return (
    <div className="bg-[#111C2D] border border-slate-800 rounded-xl p-5 shadow-xl space-y-4">
      <div>
        <h3 className="text-sm font-bold text-slate-200 uppercase tracking-wider">Engine Processing Status</h3>
        <p className="text-[10px] text-slate-500">Pipeline trigger execution state</p>
      </div>

      <div className="flex flex-col gap-4 text-xs font-mono">
        <div className={`p-4 rounded-lg border flex items-center justify-between ${getStatusColor()}`}>
          <div className="flex flex-col">
            <span className="text-[9px] text-slate-550 uppercase">Current Pipeline State</span>
            <span className="text-sm font-extrabold tracking-wider">{status}</span>
          </div>
          <span className="text-lg">
            {status === 'SUCCESS' ? '🟢' : status === 'PROCESSING' ? '⏳' : status === 'FAIL' ? '🔴' : '⚪'}
          </span>
        </div>

        <button
          onClick={onTrigger}
          disabled={status === 'PROCESSING'}
          className="w-full bg-indigo-650 hover:bg-indigo-650/90 text-white font-bold py-2 rounded-lg transition-all shadow-md uppercase tracking-wider text-[11px]"
        >
          {status === 'PROCESSING' ? 'Processing...' : 'Run Feature Engineering'}
        </button>
      </div>
    </div>
  );
};
export default ProcessingStatus;
