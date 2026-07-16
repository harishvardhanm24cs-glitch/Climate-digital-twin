import React from 'react';

export const PipelineProgress: React.FC = () => {
  const steps = [
    { title: 'Rainfall Standardization', status: '100% Complete', color: 'bg-emerald-500' },
    { title: 'Temperature Alignment', status: '100% Complete', color: 'bg-emerald-500' },
    { title: 'Coordinate Mesh (EPSG:4326)', status: '100% Complete', color: 'bg-emerald-500' },
    { title: 'Climate Master Dataset', status: 'Ready (v1.4.0)', color: 'bg-cyan-500' }
  ];

  return (
    <div className="bg-[#111C2D] rounded-xl border border-slate-800 p-5 shadow-xl mb-6">
      <h3 className="text-md font-bold text-slate-100 mb-4">Dataset Processing Pipeline Flow</h3>
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        {steps.map((s, i) => (
          <div key={i} className="bg-[#08111F] p-3.5 rounded-lg border border-slate-800 relative">
            <span className="text-xs text-slate-400 font-medium block">{s.title}</span>
            <div className="flex items-center space-x-2 mt-2">
              <span className={`w-2.5 h-2.5 rounded-full ${s.color} inline-block shadow-md`} />
              <span className="text-xs font-bold text-slate-200">{s.status}</span>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};
