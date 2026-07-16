import { useState, useEffect, useMemo } from 'react';
import { ResponsiveContainer, AreaChart, Area, XAxis, YAxis, Tooltip as ChartTooltip, ReferenceLine } from 'recharts';
import { Activity, Cpu, Clock } from 'lucide-react';

import { ClimateGlobe } from './components/ClimateGlobe';
import { ControlPanel } from './components/ControlPanel';
import { RegionalTwin } from './components/RegionalTwin';
import { ExtremeEvents, extremeEvents } from './components/ExtremeEvents';
import { NationalDataSources } from './components/module1/NationalDataSources';
import { DigitalTwinHub } from './components/module2/DigitalTwinHub';
import { ClimateAnalysisDashboard } from './components/module3/ClimateAnalysisDashboard';
import { runClimateSimulation } from './utils/simulation';
import type { PolicyInterventions, ScenarioType, RegionalHotspot } from './utils/simulation';

export default function App() {
  const [viewMode, setViewMode] = useState<'simulation' | 'data-sources' | 'digital-twin' | 'climate-analysis'>('simulation');
  // 1. Core simulation inputs
  const [scenario, setScenario] = useState<ScenarioType>('SSP2');
  const [policy, setPolicy] = useState<PolicyInterventions>({
    fossilPhaseOutYear: 2070,
    reforestationRate: 15,
    renewableShare: 20,
  });

  // 2. Timeline playback state
  const [currentYear, setCurrentYear] = useState<number>(2020);
  const [isPlaying, setIsPlaying] = useState<boolean>(false);
  const [playSpeed, setPlaySpeed] = useState<number>(500); // ms per year

  // 3. Hotspot selected
  const [selectedHotspot, setSelectedHotspot] = useState<RegionalHotspot | null>(null);

  // 4. Extreme Events state
  // Stores { [disasterId]: yearTriggered }
  const [triggeredDisasters, setTriggeredDisasters] = useState<{ [id: string]: number }>({});
  const [disasterLogs, setDisasterLogs] = useState<string[]>([]);

  // 5. Active telemetry tab (for details and charts)
  const [activeTab, setActiveTab] = useState<'temperature' | 'co2' | 'seaLevel'>('temperature');

  // Time advancement effect
  useEffect(() => {
    let interval: number | null = null;
    if (isPlaying) {
      interval = window.setInterval(() => {
        setCurrentYear((prev) => {
          if (prev >= 2100) {
            setIsPlaying(false);
            return 2100;
          }
          return prev + 1;
        });
      }, playSpeed);
    }
    return () => {
      if (interval) clearInterval(interval);
    };
  }, [isPlaying, playSpeed]);

  // Compute base simulation timeline
  const baseSimResults = useMemo(() => {
    return runClimateSimulation(scenario, policy);
  }, [scenario, policy]);

  // Apply triggered disasters to the simulation results dynamically
  // If a disaster is triggered in Year X, we apply its offset to all years >= X
  const simResults = useMemo(() => {
    return baseSimResults.map((result) => {
      let co2Offset = 0;
      let tempOffset = 0;
      let seaLevelOffset = 0;

      Object.entries(triggeredDisasters).forEach(([disasterId, triggeredYear]) => {
        if (result.year >= triggeredYear) {
          const disaster = extremeEvents.find((d) => d.id === disasterId);
          if (disaster) {
            co2Offset += disaster.co2Offset;
            tempOffset += disaster.tempOffset;
            seaLevelOffset += disaster.seaLevelOffset;
          }
        }
      });

      // Recalculate values with compound offsets
      const modifiedTemp = Math.round((result.tempAnomaly + tempOffset) * 100) / 100;
      const modifiedCo2 = Math.round((result.co2Ppm + co2Offset) * 10) / 10;
      const modifiedSeaLevel = Math.round((result.seaLevelRiseCm + seaLevelOffset) * 10) / 10;

      // Recalculate feedback states based on higher temp anomalies
      const iceLossPct = Math.max(0, Math.min(100, (modifiedTemp / 2.2) * 100));
      const amazonHealthPct = Math.max(10, result.amazonHealthPct - (tempOffset * 10)); // Degradation from spikes

      return {
        ...result,
        co2Ppm: modifiedCo2,
        tempAnomaly: modifiedTemp,
        seaLevelRiseCm: modifiedSeaLevel,
        albedoFeedbackPct: Math.round(iceLossPct),
        amazonHealthPct: Math.round(amazonHealthPct),
        isTippingPointTriggered: {
          arcticIceFree: iceLossPct >= 95,
          amazonCollapse: result.isTippingPointTriggered.amazonCollapse || modifiedTemp > 2.3,
          permafrostMelt: modifiedTemp > 1.8,
        },
      };
    });
  }, [baseSimResults, triggeredDisasters]);

  // Current year result
  const currentResult = useMemo(() => {
    return simResults.find((r) => r.year === currentYear) || simResults[0];
  }, [simResults, currentYear]);

  // Handle disaster trigger click
  const handleTriggerDisaster = (disasterId: string) => {
    const disaster = extremeEvents.find((d) => d.id === disasterId);
    if (!disaster) return;

    setTriggeredDisasters((prev) => {
      const isCurrentlyActive = prev[disasterId] !== undefined;
      const newDisasters = { ...prev };
      
      if (isCurrentlyActive) {
        // Untrigger/remove disaster
        delete newDisasters[disasterId];
        setDisasterLogs((logs) => [
          ...logs,
          `[Year ${currentYear}] DISASTER RECOVERY: ${disaster.name} offset removed. System stabilising.`,
        ]);
      } else {
        // Trigger disaster at the current simulation year
        newDisasters[disasterId] = currentYear;
        setDisasterLogs((logs) => [
          ...logs,
          `[Year ${currentYear}] CRITICAL SHOCK: ${disaster.name} triggered! Applied offset: ${
            disaster.tempOffset > 0 ? `+${disaster.tempOffset}°C ` : ''
          }${disaster.co2Offset > 0 ? `+${disaster.co2Offset}ppm ` : ''}${
            disaster.seaLevelOffset > 0 ? `+${disaster.seaLevelOffset}cm ` : ''
          }`,
        ]);
      }

      return newDisasters;
    });
  };

  // Convert triggered disasters to active IDs list
  const activeDisastersList = Object.keys(triggeredDisasters);

  // Chart configuration
  const getChartData = () => {
    return simResults.map((r) => ({
      year: r.year,
      value: activeTab === 'temperature' ? r.tempAnomaly : activeTab === 'co2' ? r.co2Ppm : r.seaLevelRiseCm,
    }));
  };

  const chartData = getChartData();

  const chartMeta = {
    temperature: { label: 'Temperature Anomaly', unit: '°C', color: '#ff3366', fill: 'rgba(255, 51, 102, 0.1)' },
    co2: { label: 'Atmospheric CO2', unit: ' ppm', color: '#ffaa00', fill: 'rgba(255, 170, 0, 0.1)' },
    seaLevel: { label: 'Sea Level Rise', unit: ' cm', color: '#00e5ff', fill: 'rgba(0, 229, 255, 0.1)' },
  }[activeTab];

  return (
    <div style={{ display: 'flex', flexDirection: 'column', height: '100vh' }}>
      
      {/* 1. Scientific HUD Header */}
      <header 
        style={{ 
          height: 'var(--header-height)', 
          background: 'var(--bg-secondary)', 
          borderBottom: '1px solid var(--border-color)',
          display: 'flex',
          alignItems: 'center',
          padding: '0 20px',
          boxShadow: '0 4px 20px rgba(0, 0, 0, 0.4)',
          position: 'relative',
          zIndex: 20
        }}
      >
        <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
          <Cpu className="spin-anim" size={24} color="var(--color-cyan)" style={{ animationDuration: '8s' }} />
          <div>
            <h1 style={{ fontSize: '1.05rem', fontWeight: 800, letterSpacing: '0.15em', textTransform: 'uppercase', color: 'var(--text-primary)' }}>
              BHARAT CLIMATE TWIN // MISSION CONTROL
            </h1>
            <span style={{ fontSize: '0.55rem', fontFamily: 'var(--font-mono)', color: 'var(--color-cyan)', letterSpacing: '0.1em' }}>
              ISRO EARTH OBSERVATION INTEGRATION PLATFORM v1.1
            </span>
          </div>
        </div>

        {/* Navigation Mode Selector */}
        <div style={{ marginLeft: '40px', display: 'flex', gap: '8px' }}>
          <button
            onClick={() => setViewMode('simulation')}
            style={{
              padding: '6px 14px',
              fontSize: '0.75rem',
              fontWeight: 'bold',
              borderRadius: '6px',
              border: '1px solid',
              borderColor: viewMode === 'simulation' ? 'var(--color-cyan)' : 'rgba(255,255,255,0.1)',
              background: viewMode === 'simulation' ? 'rgba(0, 229, 255, 0.15)' : 'transparent',
              color: viewMode === 'simulation' ? 'var(--color-cyan)' : 'var(--text-secondary)',
              cursor: 'pointer',
              transition: 'all 0.2s'
            }}
          >
            🌐 Climate Sandbox
          </button>
          <button
            onClick={() => setViewMode('data-sources')}
            style={{
              padding: '6px 14px',
              fontSize: '0.75rem',
              fontWeight: 'bold',
              borderRadius: '6px',
              border: '1px solid',
              borderColor: viewMode === 'data-sources' ? '#00D9FF' : 'rgba(255,255,255,0.1)',
              background: viewMode === 'data-sources' ? 'rgba(0, 217, 255, 0.15)' : 'transparent',
              color: viewMode === 'data-sources' ? '#00D9FF' : 'var(--text-secondary)',
              cursor: 'pointer',
              transition: 'all 0.2s'
            }}
          >
            📡 Data Sources (M1)
          </button>
          <button
            onClick={() => setViewMode('digital-twin')}
            style={{
              padding: '6px 14px',
              fontSize: '0.75rem',
              fontWeight: 'bold',
              borderRadius: '6px',
              border: '1px solid',
              borderColor: viewMode === 'digital-twin' ? '#6366F1' : 'rgba(255,255,255,0.1)',
              background: viewMode === 'digital-twin' ? 'rgba(99, 102, 241, 0.15)' : 'transparent',
              color: viewMode === 'digital-twin' ? '#818CF8' : 'var(--text-secondary)',
              cursor: 'pointer',
              transition: 'all 0.2s'
            }}
          >
            🔮 Digital Twin (M2)
          </button>
          <button
            onClick={() => setViewMode('climate-analysis')}
            style={{
              padding: '6px 14px',
              fontSize: '0.75rem',
              fontWeight: 'bold',
              borderRadius: '6px',
              border: '1px solid',
              borderColor: viewMode === 'climate-analysis' ? '#06B6D4' : 'rgba(255,255,255,0.1)',
              background: viewMode === 'climate-analysis' ? 'rgba(6, 182, 212, 0.15)' : 'transparent',
              color: viewMode === 'climate-analysis' ? '#22D3EE' : 'var(--text-secondary)',
              cursor: 'pointer',
              transition: 'all 0.2s'
            }}
          >
            📊 Analysis (M3)
          </button>
        </div>

        {/* Global status lights */}
        <div style={{ marginLeft: 'auto', display: 'flex', alignItems: 'center', gap: '20px', fontSize: '0.75rem' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
            <span className={`status-indicator ${currentResult.tempAnomaly < 2.0 ? 'green' : 'red'}`} />
            <span style={{ fontFamily: 'var(--font-mono)', color: 'var(--text-secondary)' }}>
              SYSTEM: {currentResult.tempAnomaly < 1.5 ? 'STABLE' : currentResult.tempAnomaly < 2.3 ? 'STRESSED' : 'TIPPING CASCADE'}
            </span>
          </div>
          
          <div style={{ display: 'flex', alignItems: 'center', gap: '6px', borderLeft: '1px solid rgba(255,255,255,0.08)', paddingLeft: '20px' }}>
            <Clock size={12} color="var(--text-muted)" />
            <span style={{ fontFamily: 'var(--font-mono)', color: 'var(--text-muted)' }}>
              2026.06.24T19:07:34 // D-TWIN
            </span>
          </div>
        </div>
      </header>

      {/* 2. Core View Conditional Rendering */}
      {viewMode === 'data-sources' ? (
        <main style={{ flex: 1, overflowY: 'auto' }}>
          <NationalDataSources />
        </main>
      ) : viewMode === 'digital-twin' ? (
        <main style={{ flex: 1, overflowY: 'auto' }}>
          <DigitalTwinHub />
        </main>
      ) : viewMode === 'climate-analysis' ? (
        <main style={{ flex: 1, overflowY: 'auto' }}>
          <ClimateAnalysisDashboard />
        </main>
      ) : (
      <main className="hud-grid" style={{ overflowY: 'auto' }}>
        
        {/* Left Column: Sliders Policy intervention */}
        <ControlPanel 
          scenario={scenario}
          onChangeScenario={setScenario}
          policy={policy}
          onChangePolicy={setPolicy}
          currentYear={currentYear}
          onChangeYear={setCurrentYear}
          isPlaying={isPlaying}
          onTogglePlay={setIsPlaying}
          playSpeed={playSpeed}
          onChangeSpeed={setPlaySpeed}
        />

        {/* Middle Column: Globe & Recharts Metric Chart */}
        <div style={{ display: 'flex', flexDirection: 'column', gap: '20px', minWidth: '400px' }}>
          
          {/* Globe View */}
          <ClimateGlobe 
            currentResult={currentResult}
            selectedHotspot={selectedHotspot}
            onSelectHotspot={setSelectedHotspot}
          />

          {/* Timeline Chart Panel */}
          <div className="hud-panel" style={{ height: '260px', padding: '15px' }}>
            <div className="hud-title" style={{ marginBottom: '10px' }}>
              <Activity size={14} />
              Timeline Forecast: {chartMeta.label}
              
              {/* Telemetry Chart Selector tabs */}
              <div style={{ marginLeft: 'auto', display: 'flex', gap: '4px' }}>
                <button 
                  className={`hud-tab ${activeTab === 'temperature' ? 'active' : ''}`}
                  style={{ padding: '2px 8px', fontSize: '0.6rem' }}
                  onClick={() => setActiveTab('temperature')}
                >
                  TEMP Anomaly
                </button>
                <button 
                  className={`hud-tab ${activeTab === 'co2' ? 'active' : ''}`}
                  style={{ padding: '2px 8px', fontSize: '0.6rem' }}
                  onClick={() => setActiveTab('co2')}
                >
                  CO2 ppm
                </button>
                <button 
                  className={`hud-tab ${activeTab === 'seaLevel' ? 'active' : ''}`}
                  style={{ padding: '2px 8px', fontSize: '0.6rem' }}
                  onClick={() => setActiveTab('seaLevel')}
                >
                  SEA LEVEL Rise
                </button>
              </div>
            </div>

            {/* Recharts Area Chart */}
            <div style={{ width: '100%', height: '175px' }}>
              <ResponsiveContainer width="100%" height="100%">
                <AreaChart data={chartData} margin={{ top: 10, right: 10, left: -25, bottom: 0 }}>
                  <defs>
                    <linearGradient id="chartGlow" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="5%" stopColor={chartMeta.color} stopOpacity={0.25}/>
                      <stop offset="95%" stopColor={chartMeta.color} stopOpacity={0}/>
                    </linearGradient>
                  </defs>
                  
                  <XAxis 
                    dataKey="year" 
                    stroke="var(--text-muted)" 
                    fontSize={9} 
                    tickLine={false} 
                    fontFamily="var(--font-mono)"
                  />
                  <YAxis 
                    stroke="var(--text-muted)" 
                    fontSize={9} 
                    tickLine={false}
                    fontFamily="var(--font-mono)"
                    domain={activeTab === 'temperature' ? [0, 6] : activeTab === 'co2' ? [350, 1000] : [0, 120]}
                  />
                  
                  <ChartTooltip
                    contentStyle={{
                      background: 'rgba(6, 9, 19, 0.95)',
                      border: '1px solid var(--color-cyan)',
                      borderRadius: '6px',
                      fontSize: '0.75rem',
                      fontFamily: 'var(--font-sans)',
                      color: 'var(--text-primary)',
                      boxShadow: 'var(--glow-cyan)'
                    }}
                    labelStyle={{ fontFamily: 'var(--font-mono)', fontWeight: 'bold', color: 'var(--color-cyan)' }}
                  />

                  {/* Shaded Area */}
                  <Area 
                    type="monotone" 
                    dataKey="value" 
                    stroke={chartMeta.color} 
                    strokeWidth={2}
                    fillOpacity={1} 
                    fill="url(#chartGlow)" 
                  />

                  {/* Vertical bar showing current timeline focus */}
                  <ReferenceLine 
                    x={currentYear} 
                    stroke="rgba(0, 229, 255, 0.5)" 
                    strokeDasharray="3 3"
                    label={{
                      value: `${currentYear}`,
                      fill: 'var(--color-cyan)',
                      fontSize: 8,
                      fontFamily: 'var(--font-mono)',
                      position: 'top'
                    }}
                  />
                </AreaChart>
              </ResponsiveContainer>
            </div>
          </div>
        </div>

        {/* Right Column: Regional focus & extreme events */}
        <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
          {/* Biome Focus */}
          <RegionalTwin 
            currentResult={currentResult}
            selectedHotspot={selectedHotspot}
            onSelectHotspot={setSelectedHotspot}
          />
          {/* Shock Simulator */}
          <ExtremeEvents 
            activeDisasters={activeDisastersList}
            onTriggerDisaster={handleTriggerDisaster}
            disasterLogs={disasterLogs}
          />
        </div>

      </main>
      )}

      {/* 3. Bottom Row: High-tech KPI Telemetry Readings */}
      <footer 
        style={{ 
          background: '#04070d', 
          borderTop: '1px solid rgba(0, 229, 255, 0.1)', 
          padding: '12px 20px', 
          display: 'grid', 
          gridTemplateColumns: 'repeat(4, 1fr)',
          gap: '20px',
          boxShadow: '0 -4px 20px rgba(0,0,0,0.5)',
          zIndex: 10
        }}
      >
        {/* KPI 1: Temperature */}
        <div className="metric-card" style={{ margin: 0 }}>
          <span className="metric-label">GLOBAL TEMP ANOMALY</span>
          <span className="metric-value" style={{ color: currentResult.tempAnomaly < 1.5 ? 'var(--color-green)' : currentResult.tempAnomaly < 2.3 ? 'var(--color-amber)' : 'var(--color-red)' }}>
            +{currentResult.tempAnomaly}°C
          </span>
          <span className="metric-delta" style={{ color: currentResult.tempAnomaly < 1.5 ? 'var(--color-green)' : 'var(--color-red)' }}>
            {currentResult.tempAnomaly < 1.5 ? 'SAFE ZONE' : currentResult.tempAnomaly < 2.0 ? 'WARN: PARIS LIMITS' : 'DANGER: CLIMATE TIPPING'}
          </span>
        </div>

        {/* KPI 2: CO2 ppm */}
        <div className="metric-card" style={{ margin: 0 }}>
          <span className="metric-label">ATMOSPHERIC CO2 CONC.</span>
          <span className="metric-value" style={{ color: 'var(--color-amber)' }}>
            {currentResult.co2Ppm} ppm
          </span>
          <span className="metric-delta" style={{ color: 'var(--text-secondary)' }}>
            EMISSIONS TRAJECTORY: {scenario === 'SSP1' ? 'DECLINE' : scenario === 'SSP2' ? 'STABLE' : 'EXPONENTIAL'}
          </span>
        </div>

        {/* KPI 3: Sea level */}
        <div className="metric-card" style={{ margin: 0 }}>
          <span className="metric-label">SEA LEVEL RISE ANOMALY</span>
          <span className="metric-value" style={{ color: 'var(--color-cyan)' }}>
            +{currentResult.seaLevelRiseCm} cm
          </span>
          <span className="metric-delta" style={{ color: 'var(--color-cyan)' }}>
            EXTREME COASTAL SHOCKS: {currentResult.extremeWeatherMultiplier}x FREQ
          </span>
        </div>

        {/* KPI 4: Carbon Budget */}
        <div className="metric-card" style={{ margin: 0 }}>
          <span className="metric-label">REMAINING CARBON BUDGET</span>
          <span className="metric-value" style={{ color: currentResult.carbonBudgetGtLeft > 100 ? 'var(--color-green)' : 'var(--color-red)' }}>
            {currentResult.carbonBudgetGtLeft} Gt CO2
          </span>
          <span className="metric-delta" style={{ color: currentResult.carbonBudgetGtLeft > 0 ? 'var(--color-green)' : 'var(--color-red)' }}>
            {currentResult.carbonBudgetGtLeft > 0 ? 'BUDGET ACTIVE' : 'BUDGET DEPLETED'}
          </span>
        </div>
      </footer>
    </div>
  );
}
