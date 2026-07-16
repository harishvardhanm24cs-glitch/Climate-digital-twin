import React from 'react';

interface FeatureGroup {
  type: string;
  features: { name: string; desc: string }[];
}

const FEATURE_GROUPS: FeatureGroup[] = [
  {
    type: '📅 Temporal Features',
    features: [
      { name: 'year / quarter / month', desc: 'Calendar indices' },
      { name: 'day_of_year', desc: 'Cyclical day index (1-365)' },
      { name: 'season / monsoon_phase', desc: 'Monsoon phase classifications' }
    ]
  },
  {
    type: '🌧️ Climate Features',
    features: [
      { name: 'temperature_range', desc: 'Max Temperature - Min Temperature' },
      { name: 'daily_rainfall_difference', desc: 'Observed rainfall change compared to yesterday' },
      { name: 'rainfall_trend / temperature_trend', desc: 'Observed linear regression slopes' }
    ]
  },
  {
    type: '📈 Rolling Features',
    features: [
      { name: 'rainfall_3_day_average / 7_day / 30_day', desc: 'Precipitation rolling means' },
      { name: 'temperature_3_day_average / 7_day / 30_day', desc: 'Max temperature rolling means' },
      { name: 'rolling_maximum_temperature', desc: 'Rolling 7-day maximum temp' }
    ]
  },
  {
    type: '🗺️ Spatial Features',
    features: [
      { name: 'latitude_bucket / longitude_bucket', desc: 'Resolved cell coordinate buckets' },
      { name: 'regional_mean_rainfall / temperature', desc: 'Spatial centroid averages' },
      { name: 'neighbor_count', desc: 'Count of surrounding grid boundaries' }
    ]
  }
];

export const FeatureExplorer: React.FC = () => {
  return (
    <div className="bg-[#111C2D] border border-slate-800 rounded-xl p-5 shadow-xl space-y-4">
      <div>
        <h3 className="text-sm font-bold text-slate-200 uppercase tracking-wider">Engineered Feature Explorer</h3>
        <p className="text-[10px] text-slate-500">Grouped directory of output model-ready feature parameters</p>
      </div>

      <div className="space-y-4 overflow-y-auto max-h-[300px] pr-1">
        {FEATURE_GROUPS.map((g) => (
          <div key={g.type} className="space-y-2">
            <div className="text-xs font-bold text-indigo-400 border-b border-slate-800/80 pb-1.5">{g.type}</div>
            <div className="space-y-1.5">
              {g.features.map((f) => (
                <div key={f.name} className="flex justify-between items-start text-xs bg-[#08111F] p-2 rounded border border-slate-850">
                  <span className="font-mono text-cyan-400 font-bold">{f.name}</span>
                  <span className="text-slate-400 text-[10px] text-right">{f.desc}</span>
                </div>
              ))}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};
export default FeatureExplorer;
