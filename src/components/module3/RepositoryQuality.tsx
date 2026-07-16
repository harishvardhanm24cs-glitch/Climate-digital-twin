import React from 'react';
import { QualityGauge } from './QualityGauge';

interface ProfileResult {
  present: boolean;
  status: string;
}

interface RepositoryQualityProps {
  score: number;
  profiles: Record<string, ProfileResult>;
  missingProfiles: string[];
  status: string;
}

export const RepositoryQuality: React.FC<RepositoryQualityProps> = ({
  score, profiles, missingProfiles, status
}) => {
  return (
    <div className="bg-[#111C2D] border border-slate-800 rounded-xl p-5 shadow-xl space-y-4">
      <div className="flex items-center justify-between">
        <div>
          <p className="text-[10px] text-slate-500 font-bold uppercase tracking-widest">Repository Quality</p>
          <h3 className="text-sm font-bold text-slate-200">M3 Intelligence Profile Check</h3>
        </div>
        <QualityGauge label="Quality" score={score} />
      </div>

      <div className="grid grid-cols-1 gap-2">
        {Object.entries(profiles).map(([key, val]) => (
          <div
            key={key}
            className={`flex items-center justify-between p-2.5 rounded-lg border text-xs ${
              val.present
                ? 'bg-emerald-500/5 border-emerald-500/20'
                : 'bg-red-500/5 border-red-500/20'
            }`}
          >
            <div className="flex items-center gap-2">
              <span className={`font-black text-sm ${val.present ? 'text-emerald-400' : 'text-red-400'}`}>
                {val.present ? '✓' : '✕'}
              </span>
              <span className="font-mono font-bold text-slate-200 capitalize">{key} profile</span>
            </div>
            <span className={`text-[9px] font-bold px-1.5 py-0.5 rounded border ${
              val.status === 'OK'
                ? 'bg-emerald-500/10 border-emerald-500/30 text-emerald-400'
                : 'bg-red-500/10 border-red-500/30 text-red-400'
            }`}>{val.status}</span>
          </div>
        ))}
      </div>

      {missingProfiles.length > 0 && (
        <div className="text-[10px] text-red-400 bg-red-500/5 border border-red-500/20 rounded-lg p-3">
          ⚠ Missing profiles: {missingProfiles.join(', ')}
        </div>
      )}
    </div>
  );
};
export default RepositoryQuality;
