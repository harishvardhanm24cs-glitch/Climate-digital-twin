import React from 'react';
import { QualityGauge } from './QualityGauge';

interface FeatureResult {
  present: boolean;
  non_empty: boolean;
  status: string;
}

interface FeatureQualityProps {
  score: number;
  features: Record<string, FeatureResult>;
  missingFeatures: string[];
  emptyFeatures: string[];
  status: string;
}

const STATUS_STYLE: Record<string, string> = {
  OK:      'text-emerald-400 bg-emerald-500/10 border-emerald-500/30',
  MISSING: 'text-red-400     bg-red-500/10    border-red-500/30',
  EMPTY:   'text-amber-400   bg-amber-500/10  border-amber-500/30',
};

export const FeatureQuality: React.FC<FeatureQualityProps> = ({
  score, features, missingFeatures, emptyFeatures, status
}) => {
  return (
    <div className="bg-[#111C2D] border border-slate-800 rounded-xl p-5 shadow-xl space-y-4">
      <div className="flex items-center justify-between">
        <div>
          <p className="text-[10px] text-slate-500 font-bold uppercase tracking-widest">Feature Quality</p>
          <h3 className="text-sm font-bold text-slate-200">AI Feature Set Completeness</h3>
        </div>
        <QualityGauge label="Completeness" score={score} color="indigo" />
      </div>

      <div className="space-y-2">
        {Object.entries(features).map(([key, val]) => (
          <div key={key} className="flex items-center justify-between p-2.5 rounded-lg border border-slate-800/60 bg-[#08111F]/50 text-xs">
            <div className="flex items-center gap-2">
              <span className="text-base">
                {key === 'temporal' ? '🕐' : key === 'spatial' ? '🌐' : key === 'climate' ? '☁️' : '✅'}
              </span>
              <span className="font-bold text-slate-200 capitalize">{key} features</span>
            </div>
            <span className={`text-[9px] font-bold px-1.5 py-0.5 rounded border ${STATUS_STYLE[val.status] ?? 'text-slate-400'}`}>
              {val.status}
            </span>
          </div>
        ))}
      </div>

      {(missingFeatures.length > 0 || emptyFeatures.length > 0) && (
        <div className="text-[10px] space-y-1">
          {missingFeatures.length > 0 && (
            <div className="text-red-400 bg-red-500/5 border border-red-500/20 rounded-lg p-2">
              Missing: {missingFeatures.join(', ')}
            </div>
          )}
          {emptyFeatures.length > 0 && (
            <div className="text-amber-400 bg-amber-500/5 border border-amber-500/20 rounded-lg p-2">
              Empty: {emptyFeatures.join(', ')}
            </div>
          )}
        </div>
      )}
    </div>
  );
};
export default FeatureQuality;
