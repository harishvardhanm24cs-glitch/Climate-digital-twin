import React from 'react';

export const DatasetHealth: React.FC = () => {
  const layers = [
    { name: 'Integrity Check', score: 100, status: 'PASS' },
    { name: 'Structural Schema', score: 98, status: 'PASS' },
    { name: 'Temporal Continuity', score: 95, status: 'WARNING' },
    { name: 'Spatial Mesh Alignment', score: 99, status: 'PASS' },
    { name: 'Climate Physical Bounds', score: 98.4, status: 'PASS' },
    { name: 'Metadata Verification', score: 100, status: 'PASS' }
  ];

  return (
    <div className="bg-[#111C2D] rounded-xl border border-slate-800 p-5 shadow-xl">
      <h3 className="text-md font-bold text-slate-100 mb-4">6-Layer Dataset Health Breakdown</h3>
      <div className="space-y-3">
        {layers.map((l, i) => (
          <div key={i} className="text-xs">
            <div className="flex justify-between mb-1 text-slate-300">
              <span>{l.name}</span>
              <span className="font-mono font-bold text-cyan-400">{l.score}%</span>
            </div>
            <div className="w-full bg-slate-800 rounded-full h-2 overflow-hidden">
              <div 
                className={`h-full rounded-full ${l.score > 97 ? 'bg-emerald-500' : 'bg-amber-500'}`} 
                style={{ width: `${l.score}%` }} 
              />
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};
