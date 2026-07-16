import React from 'react';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';

const SAMPLE_DATA = [
  { name: 'getCurrentAnalysis', latency: 2 },
  { name: 'getCurrentFeatures', latency: 3 },
  { name: 'getCurrentIndices',  latency: 1 },
  { name: 'getCurrentAnomalies', latency: 2 },
  { name: 'getDistrictSummary', latency: 1 },
  { name: 'getMetadata',        latency: 0.5 },
  { name: 'getCacheStatus',     latency: 0.2 },
];

export const ActivityMonitor: React.FC = () => {
  return (
    <div className="bg-[#111C2D] border border-slate-800 rounded-xl p-5 shadow-xl space-y-4">
      <div>
        <h3 className="text-sm font-bold text-slate-200 uppercase tracking-wider">API Activity Monitor</h3>
        <p className="text-[10px] text-slate-500 mt-0.5">Per-endpoint query latency (milliseconds)</p>
      </div>

      <div className="h-48 w-full">
        <ResponsiveContainer width="100%" height="100%">
          <BarChart data={SAMPLE_DATA} margin={{ top: 5, right: 10, left: -30, bottom: 40 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="#1E293B/40" />
            <XAxis
              dataKey="name"
              stroke="#64748B"
              fontSize={7}
              tickLine={false}
              angle={-30}
              textAnchor="end"
              interval={0}
            />
            <YAxis stroke="#64748B" fontSize={9} tickLine={false} unit=" ms" />
            <Tooltip
              contentStyle={{
                background: '#08111F',
                border: '1px solid #1e293b',
                borderRadius: '6px',
                fontSize: '11px',
                color: '#e2e8f0',
              }}
              formatter={(val) => [`${val} ms`, 'Latency']}
            />
            <Bar dataKey="latency" fill="#06b6d4" radius={[3, 3, 0, 0]} maxBarSize={32} />
          </BarChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
};
export default ActivityMonitor;
