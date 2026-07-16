import React from 'react';

interface CheckItem {
  label: string;
  status: 'PASS' | 'FAIL' | 'REVIEW' | 'PENDING';
  detail?: string;
}

interface ValidationChecklistProps {
  items: CheckItem[];
  title?: string;
}

const STATUS_CFG = {
  PASS:    { icon: '✓', color: 'text-emerald-400', bg: 'bg-emerald-500/10 border-emerald-500/30' },
  FAIL:    { icon: '✕', color: 'text-red-400',     bg: 'bg-red-500/10 border-red-500/30' },
  REVIEW:  { icon: '⚠', color: 'text-amber-400',   bg: 'bg-amber-500/10 border-amber-500/30' },
  PENDING: { icon: '…', color: 'text-slate-500',   bg: 'bg-slate-800/40 border-slate-700/40' },
};

export const ValidationChecklist: React.FC<ValidationChecklistProps> = ({
  items, title = 'Validation Checklist'
}) => {
  const passed = items.filter(i => i.status === 'PASS').length;
  return (
    <div className="bg-[#111C2D] border border-slate-800 rounded-xl p-5 shadow-xl space-y-4">
      <div className="flex items-center justify-between">
        <div>
          <h3 className="text-sm font-bold text-slate-200 uppercase tracking-wider">{title}</h3>
          <p className="text-[10px] text-slate-500 mt-0.5">AI readiness dimension checks</p>
        </div>
        <span className="text-[10px] font-bold text-emerald-400 bg-emerald-500/10 border border-emerald-500/30 px-2 py-0.5 rounded-full">
          {passed}/{items.length} passed
        </span>
      </div>

      <div className="space-y-2 max-h-64 overflow-auto">
        {items.map((item, i) => {
          const cfg = STATUS_CFG[item.status];
          return (
            <div
              key={i}
              className={`flex items-start gap-3 p-2.5 rounded-lg border text-xs ${cfg.bg}`}
              role="listitem"
              aria-label={`${item.label}: ${item.status}`}
            >
              <span className={`font-black text-sm mt-0.5 ${cfg.color} shrink-0`}>{cfg.icon}</span>
              <div className="flex-1">
                <span className={`font-bold ${cfg.color}`}>{item.label}</span>
                {item.detail && (
                  <p className="text-slate-400 text-[10px] mt-0.5">{item.detail}</p>
                )}
              </div>
              <span className={`text-[9px] font-bold px-1.5 py-0.5 rounded border ${cfg.bg} ${cfg.color} shrink-0`}>
                {item.status}
              </span>
            </div>
          );
        })}
      </div>
    </div>
  );
};
export default ValidationChecklist;
