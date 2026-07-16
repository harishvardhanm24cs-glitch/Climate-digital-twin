import React, { useState, useMemo } from 'react';
import { AnalysisFilters } from './AnalysisFilters';
import { ClimateSummaryCard } from './ClimateSummaryCard';
import { ClimateMap } from './ClimateMap';
import { RegionalStatistics } from './RegionalStatistics';
import { SeasonalSummary } from './SeasonalSummary';
import { TrendChart } from './TrendChart';
import { StatisticsPanel } from './StatisticsPanel';
import { ActivityTimeline } from './ActivityTimeline';
import { FeatureEngineeringDashboard } from './FeatureEngineeringDashboard';
import { ClimateIndicesDashboard } from './ClimateIndicesDashboard';
import { ClimateAnomalyDashboard } from './ClimateAnomalyDashboard';
import { ClimateRepositoryDashboard } from './ClimateRepositoryDashboard';
import AIReadinessDashboard from './AIReadinessDashboard';

// ─────────────────────────────────────────────────
// Seed Data
// ─────────────────────────────────────────────────
const SEED_SUMMARY = {
  avgRainfall: 16.78,
  avgTemp: 35.1,
  maxTemp: 38.5,
  minTemp: 22.5,
  lastUpdate: 'Today, 01:10 AM'
};

const SEED_DESCRIPTIVE_STATS = {
  rainfall: { mean: 16.78, median: 12.0, max: 45.0, min: 0.0, variance: 332.61, std_dev: 18.2376 },
  temperature: { mean: 35.1, median: 34.2, max: 38.5, min: 32.8, variance: 5.76, std_dev: 2.4 },
  risk: { mean: 1.46, median: 1.2, max: 2.8, min: 0.5, variance: 0.81, std_dev: 0.9 }
};

const SEED_REGIONAL_RANKINGS = {
  temperature_ranking: [
    { district: 'Trichy', avg_temp: 38.5, max_temp: 39.0 },
    { district: 'Thanjavur', avg_temp: 36.0, max_temp: 37.0 },
    { district: 'Coimbatore', avg_temp: 35.5, max_temp: 36.5 },
    { district: 'Kanyakumari', avg_temp: 34.2, max_temp: 35.0 },
    { district: 'Chennai', avg_temp: 33.0, max_temp: 34.0 }
  ],
  rainfall_ranking: [
    { district: 'Trichy', avg_rain: 45.0, total_rain: 50.0 },
    { district: 'Chennai', avg_rain: 21.4, total_rain: 25.0 },
    { district: 'Vellore', avg_rain: 12.0, total_rain: 15.0 },
    { district: 'Thanjavur', avg_rain: 5.5, total_rain: 8.0 },
    { district: 'Coimbatore', avg_rain: 0.0, total_rain: 0.0 }
  ]
};

const SEED_SEASONAL = {
  Monsoon: { record_count: 128, temperature: { mean: 33.12, max: 35.4 }, rainfall: { mean: 22.15, max: 48.0 }, risk: { mean: 1.82 } },
  Summer: { record_count: 96, temperature: { mean: 37.45, max: 39.8 }, rainfall: { mean: 4.8, max: 12.0 }, risk: { mean: 1.45 } },
  Winter: { record_count: 84, temperature: { mean: 28.15, max: 31.0 }, rainfall: { mean: 1.2, max: 4.0 }, risk: { mean: 0.72 } }
};

const SEED_DISTRICT_VALUES: Record<string, { temp: number; rain: number; risk: number }> = {
  Chennai: { temp: 33.0, rain: 21.4, risk: 1.2 },
  Vellore: { temp: 32.8, rain: 12.0, risk: 1.0 },
  Salem: { temp: 34.0, rain: 8.0, risk: 1.1 },
  Coimbatore: { temp: 35.5, rain: 0.0, risk: 0.9 },
  Trichy: { temp: 38.5, rain: 45.0, risk: 2.8 },
  Thanjavur: { temp: 36.0, rain: 5.5, risk: 1.8 },
  Madurai: { temp: 35.0, rain: 2.0, risk: 1.1 },
  Kanyakumari: { temp: 34.2, rain: 3.5, risk: 1.2 }
};

// Past 10 intervals data for Trend Charts
const TEMP_TREND_DATA = [
  { date: 'Interval 1', value: 33.2 },
  { date: 'Interval 2', value: 33.8 },
  { date: 'Interval 3', value: 34.5 },
  { date: 'Interval 4', value: 35.0 },
  { date: 'Interval 5', value: 34.8 },
  { date: 'Interval 6', value: 35.2 },
  { date: 'Interval 7', value: 35.6 },
  { date: 'Interval 8', value: 36.0 },
  { date: 'Interval 9', value: 35.8 },
  { date: 'Interval 10', value: 36.1 }
];

const RAIN_TREND_DATA = [
  { date: 'Interval 1', value: 12.5 },
  { date: 'Interval 2', value: 14.0 },
  { date: 'Interval 3', value: 8.5 },
  { date: 'Interval 4', value: 15.2 },
  { date: 'Interval 5', value: 24.0 },
  { date: 'Interval 6', value: 18.5 },
  { date: 'Interval 7', value: 20.1 },
  { date: 'Interval 8', value: 12.0 },
  { date: 'Interval 9', value: 15.5 },
  { date: 'Interval 10', value: 16.78 }
];

export const ClimateAnalysisDashboard: React.FC = () => {
  const [activeSubTab, setActiveSubTab] = useState<'diagnostics' | 'feature-engineering' | 'climate-indices' | 'climate-anomalies' | 'intelligence-repo' | 'ai-readiness'>('diagnostics');
  const [district, setDistrict] = useState('Tamil Nadu');
  const [variable, setVariable] = useState<'temp' | 'rain' | 'risk'>('temp');
  const [season, setSeason] = useState<'Monsoon' | 'Summer' | 'Winter' | 'Post-Monsoon'>('Monsoon');
  const [startDate, setStartDate] = useState('2026-06-01');
  const [endDate, setEndDate] = useState('2026-06-28');

  // Filtered district values (mock filter adjustments)
  const mapValues = useMemo(() => {
    if (district === 'Tamil Nadu') {
      return SEED_DISTRICT_VALUES;
    }
    // Isolate selected district, dimming others
    const isolated: Record<string, { temp: number; rain: number; risk: number }> = {};
    Object.keys(SEED_DISTRICT_VALUES).forEach((k) => {
      if (k === district) {
        isolated[k] = SEED_DISTRICT_VALUES[k];
      } else {
        isolated[k] = { temp: 20.0, rain: 0.0, risk: 0.0 }; // dim
      }
    });
    return isolated;
  }, [district]);

  return (
    <div className="min-h-screen bg-[#08111F] text-slate-100 p-6 font-sans antialiased">
      
      {/* HUD Header */}
      <header className="mb-6 flex flex-col md:flex-row md:items-center justify-between border-b border-slate-800 pb-5 gap-4">
        <div>
          <div className="flex items-center gap-3 mb-1">
            <span className="px-2.5 py-1 rounded bg-cyan-500/10 text-cyan-400 border border-cyan-500/30 text-xs font-bold uppercase tracking-widest">
              Module 3 – Analysis & Intelligence
            </span>
            <span className="text-xs text-slate-400">ISRO High Resolution Diagnostics & AI Features Store</span>
          </div>
          <h1 className="text-2xl md:text-3xl font-extrabold tracking-tight text-slate-100">
            Climate Diagnostics & Features Laboratory
          </h1>
        </div>

        {/* Sub-tab Toggle buttons */}
        <div className="flex gap-2 bg-[#111C2D] border border-slate-800 p-1 rounded-lg">
          <button
            onClick={() => setActiveSubTab('diagnostics')}
            className={`px-4 py-1.5 rounded text-xs font-bold transition-all ${
              activeSubTab === 'diagnostics' ? 'bg-cyan-600 text-white shadow' : 'text-slate-400 hover:text-slate-200'
            }`}
          >
            📊 Diagnostics (Phase 3.1)
          </button>
          <button
            onClick={() => setActiveSubTab('feature-engineering')}
            className={`px-4 py-1.5 rounded text-xs font-bold transition-all ${
              activeSubTab === 'feature-engineering' ? 'bg-indigo-600 text-white shadow' : 'text-slate-400 hover:text-slate-200'
            }`}
          >
            🧬 Feature Store (Phase 3.2)
          </button>
          <button
            onClick={() => setActiveSubTab('climate-indices')}
            className={`px-4 py-1.5 rounded text-xs font-bold transition-all ${
              activeSubTab === 'climate-indices' ? 'bg-amber-600 text-white shadow' : 'text-slate-400 hover:text-slate-200'
            }`}
          >
            🌡️ Climate Indices (Phase 3.3)
          </button>
          <button
            onClick={() => setActiveSubTab('climate-anomalies')}
            className={`px-4 py-1.5 rounded text-xs font-bold transition-all ${
              activeSubTab === 'climate-anomalies' ? 'bg-rose-600 text-white shadow' : 'text-slate-400 hover:text-slate-200'
            }`}
          >
            ⚠️ Climate Anomalies (Phase 3.4)
          </button>
          <button
            onClick={() => setActiveSubTab('intelligence-repo')}
            className={`px-4 py-1.5 rounded text-xs font-bold transition-all ${
              activeSubTab === 'intelligence-repo' ? 'bg-violet-600 text-white shadow' : 'text-slate-400 hover:text-slate-200'
            }`}
          >
            🗄️ Intelligence Repo (Phase 3.5)
          </button>
          <button
            onClick={() => setActiveSubTab('ai-readiness')}
            className={`px-4 py-1.5 rounded text-xs font-bold transition-all ${
              activeSubTab === 'ai-readiness' ? 'bg-green-600 text-white shadow' : 'text-slate-400 hover:text-slate-200'
            }`}
          >
            🎯 AI Readiness (Phase 3.6)
          </button>
        </div>
      </header>

      {activeSubTab === 'diagnostics' ? (
        /* Main Grid Layout - Diagnostics */
        <div className="grid grid-cols-1 lg:grid-cols-4 gap-6 animate-fadeIn">
          {/* Left Sidebar - Filters */}
          <div className="lg:col-span-1">
            <AnalysisFilters
              district={district}
              setDistrict={setDistrict}
              variable={variable}
              setVariable={setVariable}
              season={season}
              setSeason={setSeason}
              startDate={startDate}
              setStartDate={setStartDate}
              endDate={endDate}
              setEndDate={setEndDate}
            />
          </div>

          {/* Main Dashboard Section (3 columns wide) */}
          <div className="lg:col-span-3 space-y-6">
            {/* KPI climate summary metrics */}
            <ClimateSummaryCard {...SEED_SUMMARY} />

            {/* Interactive GIS map */}
            <ClimateMap variable={variable} districtValues={mapValues} />

            {/* Descriptive stats full details panel */}
            <StatisticsPanel {...SEED_DESCRIPTIVE_STATS} />

            {/* Regional statistics district rankings */}
            <RegionalStatistics {...SEED_REGIONAL_RANKINGS} />

            {/* Trend Analysis charts */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <TrendChart
                label="Temperature Linear Regression"
                variableName="Temperature"
                unit="°C"
                color="#ff3366"
                glowId="tempTrendGlow"
                trendMeta={{
                  slope: 0.32,
                  intercept: 32.85,
                  direction: 'INCREASING',
                  start_val: 33.2,
                  end_val: 36.1,
                  delta: 2.9
                }}
                data={TEMP_TREND_DATA}
              />
              <TrendChart
                label="Rainfall Linear Regression"
                variableName="Rainfall"
                unit="mm"
                color="#00e5ff"
                glowId="rainTrendGlow"
                trendMeta={{
                  slope: 0.48,
                  intercept: 11.24,
                  direction: 'INCREASING',
                  start_val: 12.5,
                  end_val: 16.78,
                  delta: 4.28
                }}
                data={RAIN_TREND_DATA}
              />
            </div>

            {/* Seasonal Summary & Timeline logs */}
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
              <div className="md:col-span-2">
                <SeasonalSummary seasons={SEED_SEASONAL} />
              </div>
              <div className="md:col-span-1">
                <ActivityTimeline lastAnalysisTime="01:10 AM" gridCount={5} />
              </div>
            </div>
          </div>
        </div>
      ) : activeSubTab === 'feature-engineering' ? (
        /* Render Phase 3.2 Feature Engineering Dashboard */
        <div className="animate-fadeIn">
          <FeatureEngineeringDashboard />
        </div>
      ) : activeSubTab === 'climate-indices' ? (
        /* Render Phase 3.3 Climate Indices Dashboard */
        <div className="animate-fadeIn">
          <ClimateIndicesDashboard />
        </div>
      ) : activeSubTab === 'climate-anomalies' ? (
        /* Render Phase 3.4 Climate Anomaly Dashboard */
        <div className="animate-fadeIn">
          <ClimateAnomalyDashboard />
        </div>
      ) : activeSubTab === 'intelligence-repo' ? (
        /* Render Phase 3.5 Climate Intelligence Repository Dashboard */
        <div className="animate-fadeIn">
          <ClimateRepositoryDashboard />
        </div>
      ) : (
        /* Render Phase 3.6 AI Mission Readiness Center */
        <div className="animate-fadeIn">
          <AIReadinessDashboard />
        </div>
      )}

    </div>
  );
};

export default ClimateAnalysisDashboard;

