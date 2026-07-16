import React from 'react';

interface RankItem {
  district: string;
  avg_temp?: number;
  avg_rain?: number;
  max_temp?: number;
  total_rain?: number;
}

interface RegionalProps {
  temperatureRanking: RankItem[];
  rainfallRanking: RankItem[];
}

export const RegionalStatistics: React.FC<RegionalProps> = ({
  temperatureRanking,
  rainfallRanking
}) => {
  return (
    <div className="grid grid-cols-1 md:grid-cols-2 gap-6 bg-[#111C2D] border border-slate-800 rounded-xl p-5 shadow-xl">
      
      {/* Rainfall Ranking */}
      <div className="space-y-3">
        <div>
          <h4 className="text-xs font-bold text-slate-200 uppercase tracking-wider">🌧️ District Rainfall Ranking</h4>
          <p className="text-[10px] text-slate-500">Sorted by highest mean observed precipitation</p>
        </div>
        <div className="overflow-auto max-h-52">
          <table className="w-full text-xs text-left">
            <thead className="bg-[#08111F] text-slate-400 font-semibold border-b border-slate-850 sticky top-0">
              <tr>
                <th className="p-2">Rank</th>
                <th className="p-2">District</th>
                <th className="p-2 text-right">Mean (mm)</th>
                <th className="p-2 text-right">Peak (mm)</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/40">
              {rainfallRanking.map((item, index) => (
                <tr key={item.district} className="hover:bg-slate-800/20">
                  <td className="p-2 font-mono text-cyan-400 font-bold">#0{index + 1}</td>
                  <td className="p-2 font-semibold text-slate-200">{item.district}</td>
                  <td className="p-2 text-right text-indigo-400 font-bold">{item.avg_rain}</td>
                  <td className="p-2 text-right text-slate-400">{item.total_rain}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Temperature Ranking */}
      <div className="space-y-3">
        <div>
          <h4 className="text-xs font-bold text-slate-200 uppercase tracking-wider">🌡️ District Temperature Ranking</h4>
          <p className="text-[10px] text-slate-500">Sorted by highest average maximum temperature</p>
        </div>
        <div className="overflow-auto max-h-52">
          <table className="w-full text-xs text-left">
            <thead className="bg-[#08111F] text-slate-400 font-semibold border-b border-slate-850 sticky top-0">
              <tr>
                <th className="p-2">Rank</th>
                <th className="p-2">District</th>
                <th className="p-2 text-right">Mean (°C)</th>
                <th className="p-2 text-right">Peak (°C)</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/40">
              {temperatureRanking.map((item, index) => (
                <tr key={item.district} className="hover:bg-slate-800/20">
                  <td className="p-2 font-mono text-amber-500 font-bold">#0{index + 1}</td>
                  <td className="p-2 font-semibold text-slate-200">{item.district}</td>
                  <td className="p-2 text-right text-rose-500 font-bold">{item.avg_temp}</td>
                  <td className="p-2 text-right text-slate-400">{item.max_temp}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

    </div>
  );
};
export default RegionalStatistics;
