import React, { useState, useMemo } from 'react';
import { ClimateIndexCard } from './ClimateIndexCard';
import { RainfallIndices } from './RainfallIndices';
import { TemperatureIndices } from './TemperatureIndices';
import { DistrictRanking } from './DistrictRanking';
import { IndexTimeline } from './IndexTimeline';
import { IndexStatistics } from './IndexStatistics';
import { ClimateIndexMap } from './ClimateIndexMap';
import { IndexFilter } from './IndexFilter';

// ─────────────────────────────────────────────────
// Seed Data
// ─────────────────────────────────────────────────
const SEED_SUMMARY = {
  rainfallIndex: 16.78,
  heatStressCount: 12,
  drynessIndex: 1.15,
  lastUpdate: 'Today, 02:23 AM'
};

const SEED_RAIN = {
  dailyRain: 12.0,
  r7: 16.78,
  r30: 14.50,
  intensity: 18.23,
  cwd: 4,
  cdd: 14
};

const SEED_TEMP = {
  meanTemp: 28.5,
  tempRange: 12.0,
  maxTemp: 38.5,
  minTemp: 22.0,
  stability: 1.25
};

const SEED_RANKINGS = {
  temperatureRanking: [
    { district: 'Trichy', mean_temp: 38.5 },
    { district: 'Thanjavur', mean_temp: 36.0 },
    { district: 'Coimbatore', mean_temp: 35.5 },
    { district: 'Kanyakumari', mean_temp: 34.2 },
    { district: 'Chennai', mean_temp: 33.0 }
  ],
  rainfallRanking: [
    { district: 'Trichy', mean_rain: 45.0 },
    { district: 'Chennai', mean_rain: 21.4 },
    { district: 'Vellore', mean_rain: 12.0 },
    { district: 'Thanjavur', mean_rain: 5.5 },
    { district: 'Coimbatore', mean_rain: 0.0 }
  ]
};

const SEED_STATS = {
  rainfallIntensity: { mean: 18.23, median: 15.0, max: 45.0, min: 0.0, variance: 332.61, std_dev: 18.2376 },
  meanTemperature: { mean: 28.5, median: 28.1, max: 38.5, min: 22.0, variance: 5.76, std_dev: 2.4 }
};

const SEED_DISTRICT_VALUES: Record<string, { temp: number; rain: number }> = {
  Chennai: { temp: 33.0, rain: 21.4 },
  Vellore: { temp: 32.8, rain: 12.0 },
  Salem: { temp: 34.0, rain: 8.0 },
  Coimbatore: { temp: 35.5, rain: 0.0 },
  Trichy: { temp: 38.5, rain: 45.0 },
  Thanjavur: { temp: 36.0, rain: 5.5 },
  Madurai: { temp: 35.0, rain: 2.0 },
  Kanyakumari: { temp: 34.2, rain: 3.5 }
};

export const ClimateIndicesDashboard: React.FC = () => {
  const [district, setDistrict] = useState('Tamil Nadu');
  const [variable, setVariable] = useState<'temp' | 'rain'>('temp');
  const [startDate, setStartDate] = useState('2026-06-01');
  const [endDate, setEndDate] = useState('2026-06-28');

  // Filtered district values (mock filter adjustments)
  const mapValues = useMemo(() => {
    if (district === 'Tamil Nadu') {
      return SEED_DISTRICT_VALUES;
    }
    const isolated: Record<string, { temp: number; rain: number }> = {};
    Object.keys(SEED_DISTRICT_VALUES).forEach((k) => {
      if (k === district) {
        isolated[k] = SEED_DISTRICT_VALUES[k];
      } else {
        isolated[k] = { temp: 20.0, rain: 0.0 }; // dim
      }
    });
    return isolated;
  }, [district]);

  return (
    <div className="space-y-6">
      
      {/* KPI Cards summary statistics */}
      <ClimateIndexCard {...SEED_SUMMARY} />

      {/* Main content grid split */}
      <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
        
        {/* Left Column: Filters */}
        <div className="lg:col-span-1">
          <IndexFilter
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
          <ClimateIndexMap variable={variable} districtValues={mapValues} />

          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <RainfallIndices {...SEED_RAIN} />
            <TemperatureIndices {...SEED_TEMP} />
          </div>

          <IndexStatistics {...SEED_STATS} />

          <DistrictRanking {...SEED_RANKINGS} />

          <IndexTimeline lastExecution="02:23 AM" />
        </div>

      </div>

    </div>
  );
};

export default ClimateIndicesDashboard;
