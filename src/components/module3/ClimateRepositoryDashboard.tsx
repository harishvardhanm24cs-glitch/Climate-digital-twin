import React, { useState } from 'react';
import { RepositoryHealth } from './RepositoryHealth';
import { RepositoryCard } from './RepositoryCard';
import { RepositoryExplorer } from './RepositoryExplorer';
import { RepositoryTimeline } from './RepositoryTimeline';
import { VersionHistory } from './VersionHistory';
import { MetadataViewer } from './MetadataViewer';
import { CacheStatus } from './CacheStatus';
import { RepositoryStatistics } from './RepositoryStatistics';
import { ActivityMonitor } from './ActivityMonitor';

// ─────────────────────────────────────────────────
// Seed Data
// ─────────────────────────────────────────────────
const SEED_METADATA = {
  version: '1.0.0',
  timestamp: '2026-06-28T03:09:00Z',
  region: 'Tamil Nadu, India',
  lineage: {
    module2_twin_version: '2.6.0',
    analysis_version: '3.1.0',
    feature_version: '3.2.0',
    indices_version: '3.3.0',
    anomaly_version: '3.4.0',
  },
  quality: 'VALIDATED',
  confidence: 'HIGH',
  source: 'Bharat Climate Twin Platform',
};

const SEED_VERSIONS = [
  {
    version: 'v1.0.0',
    timestamp: '03:09 AM',
    changeType: 'major' as const,
    description: 'Initial intelligence repository snapshot',
    modules: ['M3.1 Analysis', 'M3.2 Features', 'M3.3 Indices', 'M3.4 Anomalies']
  },
  {
    version: 'v0.9.0',
    timestamp: 'Yesterday',
    changeType: 'minor' as const,
    description: 'Added Climate Anomaly Engine outputs',
    modules: ['M3.4 Anomalies']
  },
  {
    version: 'v0.8.0',
    timestamp: '2 days ago',
    changeType: 'minor' as const,
    description: 'Added Climate Indices Engine outputs',
    modules: ['M3.3 Indices']
  },
  {
    version: 'v0.5.0',
    timestamp: '3 days ago',
    changeType: 'patch' as const,
    description: 'Feature Engineering profiles loaded',
    modules: ['M3.2 Features']
  },
];

const SEED_CACHE_KEYS = [
  { key: 'current_analysis',  ttlRemaining: 248 },
  { key: 'current_features',  ttlRemaining: 191 },
  { key: 'current_indices',   ttlRemaining: 163 },
  { key: 'current_anomalies', ttlRemaining: 120 },
];

const REPO_CARDS = [
  { title: 'Analysis Repository',  phase: 'Phase 3.1', icon: '📊', fileCount: 4, status: 'READY' as const, lastLoaded: '03:09 AM', queryCount: 12, color: 'cyan' as const },
  { title: 'Feature Repository',   phase: 'Phase 3.2', icon: '🧬', fileCount: 6, status: 'READY' as const, lastLoaded: '03:09 AM', queryCount: 9,  color: 'indigo' as const },
  { title: 'Indices Repository',   phase: 'Phase 3.3', icon: '🌡️', fileCount: 5, status: 'READY' as const, lastLoaded: '03:09 AM', queryCount: 15, color: 'amber' as const },
  { title: 'Anomaly Repository',   phase: 'Phase 3.4', icon: '⚠️', fileCount: 5, status: 'READY' as const, lastLoaded: '03:09 AM', queryCount: 8,  color: 'rose' as const },
];

export const ClimateRepositoryDashboard: React.FC = () => {
  const [activeCard, setActiveCard] = useState<number | null>(null);

  return (
    <div className="space-y-6">
      
      {/* Repository Health Banner */}
      <RepositoryHealth
        status="HEALTHY"
        version="1.0.0"
        lastUpdated="10 seconds ago"
        validationStatus="PASS"
      />

      {/* Repository Profile Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4">
        {REPO_CARDS.map((card, i) => (
          <RepositoryCard
            key={i}
            {...card}
            active={activeCard === i}
            onClick={() => setActiveCard(activeCard === i ? null : i)}
          />
        ))}
      </div>

      {/* Performance Metrics */}
      <RepositoryStatistics
        totalFiles={20}
        totalApiCalls={44}
        cacheHits={36}
        cacheMisses={8}
        avgLatencyMs={1.6}
        lastBuildDurationMs={712}
      />

      {/* Main content two-column layout */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Left: Explorer + Cache */}
        <div className="lg:col-span-1 space-y-6">
          <CacheStatus
            cacheSize={SEED_CACHE_KEYS.length}
            cachedKeys={SEED_CACHE_KEYS}
            status="HEALTHY"
          />
          <ActivityMonitor />
        </div>

        {/* Right: Explorer + Timeline */}
        <div className="lg:col-span-2 space-y-6">
          <RepositoryExplorer />
          <RepositoryTimeline />
        </div>
      </div>

      {/* Bottom: Version History + Metadata Viewer */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <VersionHistory versions={SEED_VERSIONS} />
        <MetadataViewer metadata={SEED_METADATA} />
      </div>

    </div>
  );
};
export default ClimateRepositoryDashboard;
