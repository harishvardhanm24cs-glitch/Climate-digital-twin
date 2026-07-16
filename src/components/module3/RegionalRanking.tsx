import React from 'react';

interface RankItem {
  district: string;
  score: number;
  severity: string;
}

interface RankingProps {
  rankings: RankItem[];
}

export const RegionalRanking: React.FC<RankingProps> = ({ rankings }) => {
  const getSeverityBadge = (sev: string) => {
    switch (sev) {
      case 'Severely Above Normal': return 'bg-red-950 text-red-400 border-red-800';
      case 'Above Normal': return 'bg-orange-950 text-orange-400 border-orange-855';
      case 'Normal': return 'bg-emerald-950 text-emerald-400 border-emerald-800';
      default: return 'bg-slate-900 text-slate-400 border-slate-700';
    }
  };

  return (
    <div className="bg-[#111C2D] border border-slate-800 rounded-xl p-5 shadow-xl space-y-3">
      <div>
        <h4 className="text-xs font-bold text-slate-200 uppercase tracking-wider">District Anomaly Rankings</h4>
        <p className="text-[10px] text-slate-500">Sorted by highest combined z-score deviation coefficients</p>
      </div>
      <div className="overflow-auto max-h-52">
        <table className="w-full text-xs text-left">
          <thead className="bg-[#08111F] text-slate-400 font-semibold border-b border-slate-850 sticky top-0">
            <tr>
              <th className="p-2">Rank</th>
              <th className="p-2">District</th>
              <th className="p-2 text-right">Combined Z-Score</th>
              <th className="p-2 text-center">Severity classification</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-800/40">
            {rankings.map((item, index) => (
              <tr key={item.district} className="hover:bg-slate-800/20">
                <td className="p-2 font-mono text-cyan-400 font-bold">#0{index + 1}</td>
                <td className="p-2 font-semibold text-slate-200">{item.district}</td>
                <td className="p-2 text-right text-indigo-400 font-mono font-bold">{item.score.toFixed(3)}</td>
                <td className="p-2 text-center">
                  <span className={`px-2 py-0.5 rounded border text-[9.5px] font-bold ${getSeverityBadge(item.severity)}`}>
                    {item.severity}
                  </span>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
};
export default RegionalRanking;
