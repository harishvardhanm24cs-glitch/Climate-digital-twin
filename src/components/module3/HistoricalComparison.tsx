import React from 'react';
import { LineChart, Line, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid, Legend } from 'recharts';

interface ComparisonProps {
  label: string;
  variableName: string;
  unit: string;
  data: { interval: string; current: number; historical: number }[];
}

export const HistoricalComparison: React.FC<ComparisonProps> = ({
  label,
  variableName,
  unit,
  data
}) => {
  return (
    <div className="bg-[#111C2D] border border-slate-800 rounded-xl p-5 shadow-xl space-y-4">
      <div>
        <h3 className="text-sm font-bold text-slate-200 uppercase tracking-wider">{label}</h3>
        <p className="text-[10px] text-slate-500">Current observations compared against historical baseline mean profiles</p>
      </div>

      <div className="h-44 w-full">
        <ResponsiveContainer width="100%" height="100%">
          <LineChart data={data} margin={{ top: 10, right: 10, left: -25, bottom: 0 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="#16253A/40" />
            <XAxis dataKey="interval" stroke="#64748B" fontSize={9} tickLine={false} />
            <YAxis stroke="#64748B" fontSize={9} tickLine={false} />
            <Tooltip
              contentStyle={{
                background: '#08111F',
                border: '1px solid #1e293b',
                borderRadius: '6px',
                fontSize: '11px',
                color: '#e2e8f0',
              }}
            />
            <Legend wrapperStyle={{ fontSize: '10px', paddingTop: '10px' }} />
            <Line
              type="monotone"
              name={`Current Observed (${unit})`}
              dataKey="current"
              stroke="#ff3366"
              strokeWidth={2}
              dot={false}
            />
            <Line
              type="monotone"
              name={`Historical Mean (${unit})`}
              dataKey="historical"
              stroke="#64748B"
              strokeWidth={1.5}
              strokeDasharray="4 4"
              dot={false}
            />
          </LineChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
};
export default HistoricalComparison;
