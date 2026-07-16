import React, { useState } from 'react';
import { FeatureCard } from './FeatureCard';
import { FeatureExplorer } from './FeatureExplorer';
import { FeatureDistribution } from './FeatureDistribution';
import { FeatureStatistics } from './FeatureStatistics';
import { FeatureCorrelation } from './FeatureCorrelation';
import { FeatureTimeline } from './FeatureTimeline';
import { DatasetPreview } from './DatasetPreview';
import { QualityIndicator } from './QualityIndicator';
import { ProcessingStatus } from './ProcessingStatus';

// ─────────────────────────────────────────────────
// Seed Data
// ─────────────────────────────────────────────────
const SEED_CARD_STATS = {
  totalFeatures: 42,
  totalRecords: 4200000,
  missingPercent: 0.2,
  featureQuality: 98
};

const SEED_DISTRIBUTION = [
  { range: '0.0 - 0.2', count: 2450 },
  { range: '0.2 - 0.4', count: 1200 },
  { range: '0.4 - 0.6', count: 680 },
  { range: '0.6 - 0.8', count: 230 },
  { range: '0.8 - 1.0', count: 50 }
];

const SEED_STATS = [
  { feature: 'rainfall', mean: 16.78, std: 18.2376, min: 0.0, max: 45.0 },
  { feature: 'max_temperature', mean: 35.1, std: 2.4, min: 32.8, max: 38.5 },
  { feature: 'min_temperature', mean: 23.6, std: 1.15, min: 22.0, max: 25.0 },
  { feature: 'drought_index', mean: 1.15, std: 0.81, min: 0.1, max: 2.1 },
  { feature: 'heatwave_index', mean: 0.05, std: 0.08, min: 0.0, max: 0.32 },
  { feature: 'rainfall_3_day_avg', mean: 15.1, std: 16.4, min: 0.0, max: 40.5 }
];

export const FeatureEngineeringDashboard: React.FC = () => {
  const [pipelineStatus, setPipelineStatus] = useState<'IDLE' | 'PROCESSING' | 'SUCCESS'>('SUCCESS');

  const handleTriggerPipeline = () => {
    setPipelineStatus('PROCESSING');
    setTimeout(() => {
      setPipelineStatus('SUCCESS');
    }, 1500);
  };

  return (
    <div className="space-y-6">
      
      {/* KPI Cards summary statistics */}
      <FeatureCard {...SEED_CARD_STATS} />

      {/* Main content grid split */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        
        {/* Left Column: Explorer & Heatmap */}
        <div className="lg:col-span-1 space-y-6">
          <FeatureExplorer />
          <FeatureCorrelation />
        </div>

        {/* Middle Column: Histograms & Tables */}
        <div className="lg:col-span-1 space-y-6">
          <FeatureDistribution label="Temperature Stress Index Distribution" data={SEED_DISTRIBUTION} />
          <FeatureStatistics stats={SEED_STATS} />
        </div>

        {/* Right Column: Status & Quality bars */}
        <div className="lg:col-span-1 space-y-6">
          <ProcessingStatus status={pipelineStatus} onTrigger={handleTriggerPipeline} />
          <QualityIndicator freshness={1.0} confidence={94} completeness={1.0} />
          <FeatureTimeline lastExecution="01:46 AM" />
        </div>

      </div>

      {/* Bottom Row: Dataset Preview grid */}
      <DatasetPreview />

    </div>
  );
};

export default FeatureEngineeringDashboard;
