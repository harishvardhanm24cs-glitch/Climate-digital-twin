import React, { useState, useMemo } from 'react';
import { AnomalyCard } from './AnomalyCard';
import { RainfallAnomalyMap } from './RainfallAnomalyMap';
import { TemperatureAnomalyMap } from './TemperatureAnomalyMap';
import { SeverityLegend } from './SeverityLegend';
import { HistoricalComparison } from './HistoricalComparison';
import { RegionalRanking } from './RegionalRanking';
import { AnomalyTimeline } from './AnomalyTimeline';
import { AnomalyStatistics } from './AnomalyStatistics';
import { FilterPanel } from './FilterPanel';

// ─────────────────────────────────────────────────
// Seed Data
// ─────────────────────────────────────────────────
const SEED_SUMMARY = {
  rainfallAnomaly: 12.50,
  tempAnomaly: 1.25,
  regionalAnomalyScore: 0.92,
  severityClass: 'Above Normal',
  lastUpdate: 'Today, 02:45 AM'
};

const SEED_DISTRICT_VALUES: Record<string, { tempAnomaly: number; rainAnomaly: number }> = {
  Chennai: { tempAnomaly: 1.0, rainAnomaly: 11.4 },
  Vellore: { tempAnomaly: 0.8, rainAnomaly: 2.0 },
  Salem: { tempAnomaly: 2.0, rainAnomaly: -2.0 },
  Coimbatore: { tempAnomaly: 3.5, rainAnomaly: -10.0 },
  Trichy: { tempAnomaly: 6.5, rainAnomaly: 35.0 },
  Thanjavur: { tempAnomaly: 4.0, rainAnomaly: -4.5 },
  Madurai: { tempAnomaly: 3.0, rainAnomaly: -8.0 },
  Kanyakumari: { tempAnomaly: 2.2, rainAnomaly: -6.5 }
};

const SEED_HIST_DATA = [
  { interval: 'Day 1', current: 33.2, historical: 32.0 },
  { interval: 'Day 2', current: 33.8, historical: 32.1 },
  { interval: 'Day 3', current: 34.5, historical: 32.0 },
  { interval: 'Day 4', current: 35.0, historical: 32.2 },
  { interval: 'Day 5', current: 34.8, historical: 32.0 },
  { interval: 'Day 6', current: 35.2, historical: 32.1 },
  { interval: 'Day 7', current: 35.6, historical: 32.3 },
  { interval: 'Day 8', current: 36.0, historical: 32.0 },
  { interval: 'Day 9', current: 35.8, historical: 32.2 },
  { interval: 'Day 10', current: 36.1, historical: 32.0 }
];

const SEED_RANKINGS = [
  { district: 'Trichy', score: 2.6, severity: 'Severely Above Normal' },
  { district: 'Thanjavur', score: 1.6, severity: 'Above Normal' },
  { district: 'Coimbatore', score: 1.4, severity: 'Above Normal' },
  { district: 'Kanyakumari', score: 0.88, severity: 'Slightly Above Normal' },
  { district: 'Chennai', score: 0.4, severity: 'Normal' }
];

const SEED_STATS = {
  rainfallDevs: { mean: 6.78, median: 2.0, max: 35.0, min: -10.0, variance: 212.6, std_dev: 14.58 },
  temperatureDevs: { mean: 2.87, median: 2.6, max: 6.5, min: 0.8, variance: 3.12, std_dev: 1.76 }
};

export const ClimateAnomalyDashboard: React.FC = () => {
  const [district, setDistrict] = useState('Tamil Nadu');
  const [variable, setVariable] = useState<'temp' | 'rain'>('temp');
  const [startDate, setStartDate] = useState('2026-06-01');
  const [endDate, setEndDate] = useState('2026-06-28');

  // Filtered district values (mock filter adjustments)
  const mapValues = useMemo(() => {
    if (district === 'Tamil Nadu') {
      return SEED_DISTRICT_VALUES;
    }
    const isolated: Record<string, { tempAnomaly: number; rainAnomaly: number }> = {};
    Object.keys(SEED_DISTRICT_VALUES).forEach((k) => {
      if (k === district) {
        isolated[k] = SEED_DISTRICT_VALUES[k];
      } else {
        isolated[k] = { tempAnomaly: 0.0, rainAnomaly: 0.0 }; // dim
      }
    });
    return isolated;
  }, [district]);

  return (
    <div className="space-y-6">
      
      {/* KPI Cards summary statistics */}
      <AnomalyCard {...SEED_SUMMARY} />

      {/* Main content grid split */}
      <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
        
        {/* Left Column: Filters */}
        <div className="lg:col-span-1">
          <FilterPanel
            district={district}
            setDistrict={setDistrict}
            variable={variable}
            setVariable={setVariable}
            startDate={startDate}
            setStartDate={setStartDate}
            endDate={endDate}
            setEndDate={setEndDate}
          />
        </div>

        {/* Middle Column: Maps & Diagnostics */}
        <div className="lg:col-span-3 space-y-6">
          {variable === 'temp' ? (
            <TemperatureAnomalyMap districtValues={mapValues} />
          ) : (
            <RainfallAnomalyMap districtValues={mapValues} />
          )}

          <SeverityLegend />

          <HistoricalComparison
            label="Observed Temperature Deviation vs Baseline Mean"
            variableName="Temperature"
            unit="°C"
            data={SEED_HIST_DATA}
          />

          <AnomalyStatistics {...SEED_STATS} />

          <RegionalRanking rankings={SEED_RANKINGS} />

          <AnomalyTimeline lastExecution="02:45 AM" />
        </div>

      </div>

    </div>
  );
};

export default ClimateAnomalyDashboard;
