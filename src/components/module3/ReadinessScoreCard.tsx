import React from 'react';
import { QualityGauge } from './QualityGauge';

interface ReadinessScoreCardProps {
  aiReadinessScore: number;
  gateStatus: 'PASS' | 'FAIL';
  timestamp: string;
  dimensionScores: Record<string, number>;
}

const DIMENSION_LABELS: Record<string, { label: string; icon: string }> = {
  repository_completeness: { label: 'Repository Quality',  icon: '📦' },
  feature_completeness:    { label: 'Feature Completeness', icon: '🧬' },
  quality_score:           { label: 'Intelligence Quality', icon: '⭐' },
  temporal_coverage:       { label: 'Temporal Coverage',   icon: '🕐' },
  spatial_coverage:        { label: 'Spatial Coverage',    icon: '🌐' },
  metadata_integrity:      { label: 'Metadata Integrity',  icon: '📋' },
};

export const ReadinessScoreCard: React.FC<ReadinessScoreCardProps> = ({
  aiReadinessScore, gateStatus, timestamp, dimensionScores
}) => {
  const barPct = Math.min(100, aiReadinessScore);
  const gateOk = gateStatus === 'PASS';

  return (
    <div className="bg-gradient-to-br from-[#0f1e30] to-[#0a1520] border border-cyan-900/40 rounded-2xl p-6 shadow-2xl space-y-6">

      {/* Header */}
      <div className="flex items-center justify-between flex-wrap gap-3">
        <div>
          <p className="text-[10px] text-slate-500 font-bold uppercase tracking-widest mb-0.5">
            Overall AI Readiness
          </p>
          <h2 className="text-2xl font-black text-slate-100">Mission Readiness Score</h2>
        </div>
        <div className={`flex items-center gap-2 px-4 py-1.5 rounded-full border font-bold text-sm ${
          gateOk
            ? 'bg-emerald-500/10 border-emerald-500/40 text-emerald-400'
            : 'bg-red-500/10 border-red-500/40 text-red-400'
        }`}>
          <span className={`w-2 h-2 rounded-full animate-pulse ${gateOk ? 'bg-emerald-400' : 'bg-red-400'}`} />
          {gateOk ? 'AI-READY' : 'BLOCKED'}
        </div>
      </div>

      {/* Main Score Bar */}
      <div className="space-y-2">
        <div className="flex items-end justify-between">
          <span className="text-5xl font-black text-cyan-400 font-mono">{aiReadinessScore}%</span>
          <span className="text-[10px] text-slate-500 font-mono">{timestamp}</span>
        </div>
        <div className="w-full bg-slate-800 rounded-full h-3 overflow-hidden">
          <div
            className="h-3 rounded-full bg-gradient-to-r from-cyan-600 to-emerald-500 transition-all duration-1000"
            style={{ width: `${barPct}%` }}
            role="progressbar"
            aria-valuenow={aiReadinessScore}
            aria-valuemin={0}
            aria-valuemax={100}
            aria-label="AI Readiness Score"
          />
        </div>
        <div className="flex justify-between text-[9px] text-slate-600 font-mono">
          <span>0%</span><span>50%</span><span>100%</span>
        </div>
      </div>

      {/* Dimension Gauges */}
      <div className="grid grid-cols-3 md:grid-cols-6 gap-4 pt-2">
        {Object.entries(dimensionScores).map(([key, score]) => {
          const info = DIMENSION_LABELS[key] ?? { label: key, icon: '📊' };
          return (
            <QualityGauge key={key} label={`${info.icon} ${info.label}`} score={score} />
          );
        })}
      </div>
    </div>
  );
};
export default ReadinessScoreCard;
