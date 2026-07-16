import React from 'react';

interface FeatureStatItem {
  feature: string;
  mean: number;
  std: number;
  min: number;
  max: number;
}

interface StatisticsProps {
  stats: FeatureStatItem[];
}

export const FeatureStatistics: React.FC<StatisticsProps> = ({ stats }) => {
  return (
    <div className="bg-[#111C2D] border border-slate-800 rounded-xl p-5 shadow-xl space-y-4">
      <div>
        <h3 className="text-sm font-bold text-slate-200 uppercase tracking-wider">Feature Parameter Statistics</h3>
        <p className="text-[10px] text-slate-500">Descriptive metrics computed across generated datasets</p>
      </div>

      <div className="overflow-auto max-h-52">
        <table className="w-full text-xs text-left">
          <thead className="bg-[#08111F] text-slate-400 font-semibold border-b border-slate-850 sticky top-0">
            <tr>
              <th className="p-2">Feature Name</th>
              <th className="p-2 text-right">Mean</th>
              <th className="p-2 text-right">Std Dev</th>
              <th className="p-2 text-right">Min</th>
              <th className="p-2 text-right">Max</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-800/40">
            {stats.map((s) => (
              <tr key={s.feature} className="hover:bg-slate-800/20 font-mono text-[10.5px]">
                <td className="p-2 text-cyan-400 font-bold">{s.feature}</td>
                <td className="p-2 text-right text-slate-200">{s.mean}</td>
                <td className="p-2 text-right text-slate-400">{s.std}</td>
                <td className="p-2 text-right text-slate-400">{s.min}</td>
                <td className="p-2 text-right text-rose-500 font-bold">{s.max}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
};
export default FeatureStatistics;
