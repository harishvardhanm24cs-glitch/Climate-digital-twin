import React from 'react';
import { ImportProgress } from './ImportProgress';

export const ImportQueue: React.FC = () => {
  const queueItems = [
    { name: 'rainfall_2024.nc', source: 'IMD Rainfall', status: 'Imported', progress: 100, size: '2.4 GB' },
    { name: 'max_temp_2024.grd', source: 'IMD Max Temp', status: 'Imported', progress: 100, size: '980 MB' },
    { name: 'min_temp_2024.grd', source: 'IMD Min Temp', status: 'Imported', progress: 100, size: '950 MB' },
    { name: 'insat_lst_2024.nc', source: 'INSAT LST', status: 'Waiting', progress: 0, size: '1.8 GB' }
  ];

  return (
    <div className="bg-[#111C2D] rounded-xl border border-slate-800 p-5 shadow-xl">
      <h3 className="text-md font-bold text-slate-100 mb-4">Dataset Import Queue & Stream Telemetry</h3>
      <div className="overflow-x-auto">
        <table className="w-full text-left text-xs text-slate-300">
          <thead className="bg-[#08111F] text-slate-400 font-semibold border-b border-slate-800">
            <tr>
              <th className="p-3">File Name</th>
              <th className="p-3">Source</th>
              <th className="p-3">Status</th>
              <th className="p-3 w-1/3">Import Progress</th>
              <th className="p-3 text-right">Size</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-800/60">
            {queueItems.map((item, idx) => (
              <tr key={idx} className="hover:bg-[#16253A]/50">
                <td className="p-3 font-mono font-semibold text-cyan-400">{item.name}</td>
                <td className="p-3 text-slate-300">{item.source}</td>
                <td className="p-3">
                  <span className={`px-2 py-0.5 rounded text-xs font-bold ${
                    item.status === "Imported" ? "bg-emerald-950 text-emerald-400" : "bg-slate-800 text-slate-400"
                  }`}>
                    {item.status}
                  </span>
                </td>
                <td className="p-3">
                  <ImportProgress progressPct={item.progress} status={item.status} />
                </td>
                <td className="p-3 text-right font-mono font-semibold text-emerald-400">{item.size}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
};
