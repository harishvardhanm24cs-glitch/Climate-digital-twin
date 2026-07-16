import React from 'react';

export const ActivityTimeline: React.FC = () => {
  const activities = [
    { id: 1, time: '10 mins ago', type: 'IMPORT', title: 'IMD Daily Precipitation Grids Synched', detail: 'Added 24 new gridded NetCDF slices to archive repository.' },
    { id: 2, time: '25 mins ago', type: 'HEALTH', title: 'INSAT-3D Satellite Telemetry Ping Verified', detail: 'Endpoint latency measured at 14.2ms. All channels operational.' },
    { id: 3, time: '1 hour ago', type: 'METADATA', title: 'MOSDAC SST Archive Schema Refreshed', detail: 'Updated satellite metadata catalog index.' }
  ];

  return (
    <div className="bg-[#111C2D] rounded-xl border border-slate-800 p-5 shadow-xl">
      <h3 className="text-md font-bold text-slate-100 mb-4">Integration Activity Timeline</h3>
      <div className="space-y-4">
        {activities.map((item) => (
          <div key={item.id} className="flex items-start space-x-3 text-xs border-l-2 border-cyan-500 pl-3 py-0.5">
            <div className="flex-1">
              <div className="flex items-center justify-between">
                <span className="font-semibold text-slate-200">{item.title}</span>
                <span className="text-slate-500">{item.time}</span>
              </div>
              <p className="text-slate-400 mt-0.5">{item.detail}</p>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};
