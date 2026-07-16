import React from 'react';
import { AreaChart, Area, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid } from 'recharts';

interface TrendMeta {
  slope: number;
  intercept: number;
  direction: 'INCREASING' | 'DECREASING' | 'STABLE';
  start_val: number;
  end_val: number;
  delta: number;
}

interface TrendChartProps {
  label: string;
  variableName: string;
  unit: string;
  color: string;
  glowId: string;
  trendMeta: TrendMeta;
  data: { date: string; value: number }[];
}

export const TrendChart: React.FC<TrendChartProps> = ({
  label,
  variableName,
  unit,
  color,
  glowId,
  trendMeta,
  data
}) => {
  return (
    <div className="bg-[#111C2D] border border-slate-800 rounded-xl p-5 shadow-xl space-y-4">
      {/* Header and statistics */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between border-b border-slate-800/80 pb-3 gap-2">
        <div>
          <h4 className="text-xs font-bold text-slate-200 uppercase tracking-wider">{label}</h4>
          <p className="text-[10px] text-slate-500">Regression line slope over timeline sequence</p>
        </div>
        
        {/* Slope status */}
        <div className="flex gap-2 text-[10px] font-mono">
          <div className="bg-[#08111F] px-2.5 py-1 rounded border border-slate-850">
            <span className="text-slate-500">Slope: </span>
            <span className={trendMeta.slope >= 0 ? 'text-rose-400 font-bold' : 'text-emerald-400 font-bold'}>
              {trendMeta.slope >= 0 ? `+${trendMeta.slope}` : trendMeta.slope}
            </span>
          </div>
          <div className="bg-[#08111F] px-2.5 py-1 rounded border border-slate-850">
            <span className="text-slate-500">Delta: </span>
            <span className={trendMeta.delta >= 0 ? 'text-rose-400 font-bold' : 'text-emerald-400 font-bold'}>
              {trendMeta.delta >= 0 ? `+${trendMeta.delta}` : trendMeta.delta}{unit}
            </span>
          </div>
          <div className={`px-2.5 py-1 rounded border font-bold ${
            trendMeta.direction === 'INCREASING'
              ? 'bg-red-950 text-red-400 border-red-800'
              : trendMeta.direction === 'DECREASING'
              ? 'bg-emerald-950 text-emerald-400 border-emerald-800'
              : 'bg-slate-900 text-slate-400 border-slate-700'
          }`}>
            {trendMeta.direction}
          </div>
        </div>
      </div>

      {/* Chart container */}
      <div className="h-44 w-full">
        <ResponsiveContainer width="100%" height="100%">
          <AreaChart data={data} margin={{ top: 10, right: 10, left: -25, bottom: 0 }}>
            <defs>
              <linearGradient id={glowId} x1="0" y1="0" x2="0" y2="1">
                <stop offset="5%" stopColor={color} stopOpacity={0.25} />
                <stop offset="95%" stopColor={color} stopOpacity={0} />
              </linearGradient>
            </defs>
            <CartesianGrid strokeDasharray="3 3" stroke="#16253A/40" />
            <XAxis dataKey="date" stroke="#64748B" fontSize={9} tickLine={false} />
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
            <Area
              type="monotone"
              dataKey="value"
              stroke={color}
              strokeWidth={2}
              fill={`url(#${glowId})`}
            />
          </AreaChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
};
export default TrendChart;
