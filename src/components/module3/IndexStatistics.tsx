import React from 'react';

interface StatSummary {
  mean: number;
  median: number;
  max: number;
  min: number;
  variance: number;
  std_dev: number;
}

interface StatisticsProps {
  rainfallIntensity: StatSummary;
  meanTemperature: StatSummary;
}

export const IndexStatistics: React.FC<StatisticsProps> = ({
  rainfallIntensity,
  meanTemperature
}) => {
  const params = [
    { name: '🌧️ Rainfall Intensity (mm/wet-day)', data: rainfallIntensity, color: 'text-indigo-400' },
    { name: '🌡️ Mean Temperature (°C)', data: meanTemperature, color: 'text-rose-450' }
  ];

  return (
    <div className="bg-[#111C2D] border border-slate-800 rounded-xl p-5 shadow-xl space-y-4">
      <div>
        <h3 className="text-sm font-bold text-slate-200 uppercase tracking-wider">Descriptive Stats on Calculated Indices</h3>
        <p className="text-[10px] text-slate-500">Overview of calculated variance and standard deviations</p>
      </div>

      <div className="space-y-4">
        {params.map((p, idx) => (
          <div key={idx} className="bg-[#08111F] rounded-lg border border-slate-850 p-4">
            <div className={`text-xs font-bold ${p.color} border-b border-slate-800/80 pb-2 mb-3`}>
              {p.name}
            </div>
            
            <div className="grid grid-cols-3 sm:grid-cols-6 gap-2 text-center text-xs">
              {[
                { k: 'Mean', v: p.data.mean },
                { k: 'Median', v: p.data.median },
                { k: 'Maximum', v: p.data.max },
                { k: 'Minimum', v: p.data.min },
                { k: 'Variance', v: p.data.variance },
                { k: 'Std Dev', v: p.data.std_dev }
              ].map((m, i) => (
                <div key={i} className="bg-[#111C2D] p-2 rounded border border-slate-800/50">
                  <div className="text-[9px] text-slate-500 font-semibold">{m.k}</div>
                  <div className="text-xs font-mono font-bold text-slate-200 mt-1">{m.v}</div>
                </div>
              ))}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};
export default IndexStatistics;
