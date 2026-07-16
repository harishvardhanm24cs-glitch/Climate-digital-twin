import React from 'react';

export const LineageViewer: React.FC = () => {
  const lineageLogs = [
    { id: 'IMP-2024-001', name: 'IMD Rain Master Package v1.5', records: '1,420,000', status: 'PERSISTED', date: 'Today' },
    { id: 'IMP-2024-002', name: 'IMD Max Temp Master Package v1.5', records: '980,000', status: 'PERSISTED', date: 'Today' },
    { id: 'IMP-2024-003', name: 'IMD Min Temp Master Package v1.5', records: '846,231', status: 'PERSISTED', date: 'Today' }
  ];

  return (
    <div className="bg-[#111C2D] rounded-xl border border-slate-800 p-5 shadow-xl">
      <h3 className="text-md font-bold text-slate-100 mb-3">Data Lineage & Import Audit Trail</h3>
      <div className="space-y-3">
        {lineageLogs.map((item) => (
          <div key={item.id} className="bg-[#08111F] p-3 rounded-lg border border-slate-800 flex items-center justify-between text-xs">
            <div>
              <div className="font-bold text-slate-200">{item.name}</div>
              <span className="text-slate-500 font-mono">{item.id} • {item.records} records</span>
            </div>
            <span className="px-2 py-1 bg-emerald-950 text-emerald-400 border border-emerald-800 rounded font-bold text-xs">
              {item.status}
            </span>
          </div>
        ))}
      </div>
    </div>
  );
};
