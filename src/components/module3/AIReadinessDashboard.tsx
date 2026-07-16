import React, { useState } from 'react';
import { ReadinessScoreCard } from '../ReadinessScoreCard';
import { RepositoryQuality } from '../RepositoryQuality';
import { FeatureQuality } from '../FeatureQuality';
import { SpatialCoverage } from '../SpatialCoverage';
import { TemporalCoverage } from '../TemporalCoverage';
import { Recommendations } from '../Recommendations';
import { ReadinessTimeline } from '../ReadinessTimeline';
import { ValidationChecklist } from '../ValidationChecklist';

// ─────────────────────────────────────────────────
// Seed Data — representative of real engine output
// ─────────────────────────────────────────────────
const SEED_DIMENSION_SCORES = {
  repository_completeness: 98,
  feature_completeness:    99,
  quality_score:           98,
  temporal_coverage:       97,
  spatial_coverage:        100,
  metadata_integrity:      100,
};

const SEED_PROFILES = {
  analysis:  { present: true,  status: 'OK' },
  features:  { present: true,  status: 'OK' },
  indices:   { present: true,  status: 'OK' },
  anomalies: { present: true,  status: 'OK' },
  metadata:  { present: true,  status: 'OK' },
};

const SEED_FEATURES = {
  temporal: { present: true, non_empty: true, status: 'OK' },
  spatial:  { present: true, non_empty: true, status: 'OK' },
  climate:  { present: true, non_empty: true, status: 'OK' },
  quality:  { present: true, non_empty: true, status: 'OK' },
};

const COVERED_DISTRICTS = [
  'Chennai', 'Coimbatore', 'Madurai', 'Trichy', 'Salem',
  'Vellore', 'Thanjavur', 'Kanyakumari', 'Dindigul', 'Erode',
  'Tirunelveli', 'Tiruppur', 'Thoothukudi', 'Namakkal', 'Karur',
];

const SEED_RECS = [
  {
    priority: 'OK' as const,
    dimension: 'All Dimensions',
    issue: 'No issues detected.',
    action: 'Climate Intelligence Repository is fully ready for Module 4 AI Prediction.',
  },
];

const SEED_CHECKLIST = [
  { label: 'Repository completeness verified',  status: 'PASS' as const, detail: 'All 5 profiles present' },
  { label: 'Feature completeness verified',      status: 'PASS' as const, detail: '4/4 feature sets populated' },
  { label: 'Spatial coverage ≥ 80%',            status: 'PASS' as const, detail: '15/15 TN districts covered' },
  { label: 'Temporal freshness < 24 h',          status: 'PASS' as const, detail: 'Snapshot 10 minutes old' },
  { label: 'Metadata integrity 100%',            status: 'PASS' as const, detail: 'All 7 metadata keys present' },
  { label: 'Gate validation passed',             status: 'PASS' as const, detail: 'All dimensions above threshold' },
  { label: 'AI Readiness Score ≥ 95%',           status: 'PASS' as const, detail: 'Score: 98.8%' },
  { label: 'Recommendations reviewed',           status: 'PASS' as const, detail: 'No blocking issues' },
];

const SEED_TIMELINE = [
  { time: '03:09 AM', phase: 'Phase 3.6', event: 'Repository loaded from Phase 3.5',    status: 'PASS' as const },
  { time: '03:09 AM', phase: 'Phase 3.6', event: 'Repository Quality assessed',          status: 'PASS' as const, score: 98 },
  { time: '03:09 AM', phase: 'Phase 3.6', event: 'Feature Completeness assessed',        status: 'PASS' as const, score: 99 },
  { time: '03:09 AM', phase: 'Phase 3.6', event: 'Spatial Coverage assessed',            status: 'PASS' as const, score: 100 },
  { time: '03:09 AM', phase: 'Phase 3.6', event: 'Temporal Coverage assessed',           status: 'PASS' as const, score: 97 },
  { time: '03:09 AM', phase: 'Phase 3.6', event: 'Metadata Integrity assessed',          status: 'PASS' as const, score: 100 },
  { time: '03:09 AM', phase: 'Phase 3.6', event: 'Composite AI Readiness Score computed', status: 'PASS' as const, score: 98.8 },
  { time: '03:09 AM', phase: 'Phase 3.6', event: 'Gate validation passed',               status: 'PASS' as const },
  { time: '03:09 AM', phase: 'Phase 3.6', event: 'AI Readiness Report persisted',        status: 'PASS' as const },
];

type Tab = 'overview' | 'quality' | 'coverage' | 'validation' | 'recommendations';

const TABS: { id: Tab; label: string; icon: string }[] = [
  { id: 'overview',       label: 'Overview',       icon: '🎯' },
  { id: 'quality',        label: 'Quality',         icon: '⭐' },
  { id: 'coverage',       label: 'Coverage',        icon: '🌐' },
  { id: 'validation',     label: 'Validation',      icon: '✅' },
  { id: 'recommendations', label: 'Recommendations', icon: '💡' },
];

const AIReadinessDashboard: React.FC = () => {
  const [tab, setTab] = useState<Tab>('overview');

  const handleExport = () => {
    const data = {
      ai_readiness_score: 98.8,
      gate_status: 'PASS',
      dimension_scores: SEED_DIMENSION_SCORES,
      timestamp: new Date().toISOString(),
    };
    const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'ai_readiness_report.json';
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="space-y-6">

      {/* ── Page Header ───────────────────────────────── */}
      <header className="flex items-center justify-between flex-wrap gap-4">
        <div>
          <div className="flex items-center gap-2 mb-1">
            <span className="text-[10px] font-bold uppercase tracking-widest text-violet-400 bg-violet-500/10 border border-violet-500/30 px-2 py-0.5 rounded">
              Phase 3.6
            </span>
            <span className="text-[10px] text-slate-500 font-semibold uppercase tracking-widest">
              AI Mission Readiness Center
            </span>
          </div>
          <h1 className="text-xl font-black text-slate-100">Climate Readiness Assessment</h1>
          <p className="text-[11px] text-slate-500 mt-0.5">
            Validating that the Climate Intelligence Repository is production-ready for Module 4 AI Prediction
          </p>
        </div>
        <button
          onClick={handleExport}
          aria-label="Export AI readiness report as JSON"
          className="flex items-center gap-2 px-4 py-2 bg-violet-600 hover:bg-violet-500 text-white text-xs font-bold rounded-lg transition-all"
        >
          📥 Export Report
        </button>
      </header>

      {/* ── Mission Readiness Score Hero ──────────────── */}
      <ReadinessScoreCard
        aiReadinessScore={98.8}
        gateStatus="PASS"
        timestamp="Today, 03:09 AM"
        dimensionScores={SEED_DIMENSION_SCORES}
      />

      {/* ── Sub-Navigation ────────────────────────────── */}
      <nav
        aria-label="Readiness assessment sections"
        className="flex flex-wrap gap-2 bg-[#0a1520] border border-slate-800 rounded-xl p-2"
      >
        {TABS.map(t => (
          <button
            key={t.id}
            onClick={() => setTab(t.id)}
            aria-current={tab === t.id ? 'page' : undefined}
            className={`flex items-center gap-1.5 px-4 py-1.5 rounded-lg text-xs font-bold transition-all ${
              tab === t.id
                ? 'bg-violet-600 text-white shadow-lg'
                : 'text-slate-400 hover:text-slate-200 hover:bg-slate-800/60'
            }`}
          >
            <span>{t.icon}</span> {t.label}
          </button>
        ))}
      </nav>

      {/* ── Tab Content ───────────────────────────────── */}
      <div className="animate-fadeIn">

        {/* Overview */}
        {tab === 'overview' && (
          <div className="space-y-6">
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              <ValidationChecklist items={SEED_CHECKLIST} />
              <ReadinessTimeline events={SEED_TIMELINE} />
            </div>
          </div>
        )}

        {/* Quality */}
        {tab === 'quality' && (
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <RepositoryQuality
              score={98}
              profiles={SEED_PROFILES}
              missingProfiles={[]}
              status="PASS"
            />
            <FeatureQuality
              score={99}
              features={SEED_FEATURES}
              missingFeatures={[]}
              emptyFeatures={[]}
              status="PASS"
            />
          </div>
        )}

        {/* Coverage */}
        {tab === 'coverage' && (
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <SpatialCoverage
              score={100}
              coveredDistricts={COVERED_DISTRICTS}
              missingDistricts={[]}
              totalExpected={15}
              totalCovered={15}
              status="PASS"
            />
            <TemporalCoverage
              score={97}
              freshnessOk={true}
              lineagePresent={true}
              snapshotAgeSeconds={600}
              issues={[]}
              status="PASS"
            />
          </div>
        )}

        {/* Validation */}
        {tab === 'validation' && (
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <ValidationChecklist
              title="Full Readiness Gate Checks"
              items={SEED_CHECKLIST}
            />
            <ReadinessTimeline events={SEED_TIMELINE} />
          </div>
        )}

        {/* Recommendations */}
        {tab === 'recommendations' && (
          <Recommendations items={SEED_RECS} />
        )}
      </div>
    </div>
  );
};

export default AIReadinessDashboard;
