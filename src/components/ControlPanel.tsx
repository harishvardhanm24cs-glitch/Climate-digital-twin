import React from 'react';
import { Play, Pause, RotateCcw, Sliders, Calendar, Zap, Leaf, ShieldAlert } from 'lucide-react';
import type { ScenarioType, PolicyInterventions } from '../utils/simulation';

interface ControlPanelProps {
  scenario: ScenarioType;
  onChangeScenario: (scenario: ScenarioType) => void;
  policy: PolicyInterventions;
  onChangePolicy: (policy: PolicyInterventions) => void;
  currentYear: number;
  onChangeYear: (year: number) => void;
  isPlaying: boolean;
  onTogglePlay: (play: boolean) => void;
  playSpeed: number; // in ms per year
  onChangeSpeed: (speed: number) => void;
}

export const ControlPanel: React.FC<ControlPanelProps> = ({
  scenario,
  onChangeScenario,
  policy,
  onChangePolicy,
  currentYear,
  onChangeYear,
  isPlaying,
  onTogglePlay,
  playSpeed,
  onChangeSpeed,
}) => {

  const handleSliderChange = (key: keyof PolicyInterventions, value: number) => {
    onChangePolicy({
      ...policy,
      [key]: value,
    });
  };

  const handleReset = () => {
    onChangePolicy({
      fossilPhaseOutYear: 2070,
      reforestationRate: 15,
      renewableShare: 20,
    });
    onChangeYear(2020);
    onTogglePlay(false);
  };

  // Calculate policy effectiveness rating (0 - 100)
  const getPolicyRating = () => {
    // Earlier phaseout is better (2025 is max, 2100 is min)
    const phaseOutScore = Math.max(0, 100 - (policy.fossilPhaseOutYear - 2025) * 1.33);
    const reforestScore = policy.reforestationRate;
    const renewableScore = policy.renewableShare;
    
    const overall = Math.round((phaseOutScore * 0.5) + (reforestScore * 0.2) + (renewableScore * 0.3));
    
    if (overall >= 75) return { score: overall, text: 'CRITICAL MITIGATION TRACK', color: 'var(--color-green)' };
    if (overall >= 45) return { score: overall, text: 'MODERATE TRANSITION TRACK', color: 'var(--color-amber)' };
    return { score: overall, text: 'HIGH EMISSIONS INACTION TRACK', color: 'var(--color-red)' };
  };

  const rating = getPolicyRating();

  return (
    <div className="hud-panel" style={{ minWidth: '320px' }}>
      <div className="hud-title">
        <Sliders size={16} />
        Twin Controller Panel
      </div>

      {/* Scenario Selection */}
      <div style={{ marginBottom: '20px' }}>
        <div className="hud-slider-label">
          <span style={{ fontSize: '0.75rem', fontWeight: 600 }}>IPCC SCENARIO BASELINE</span>
        </div>
        <div className="hud-tabs">
          <button 
            className={`hud-tab ${scenario === 'SSP1' ? 'active' : ''}`}
            onClick={() => onChangeScenario('SSP1')}
            title="SSP1-2.6: Strict environmental regulations, low carbon trajectory."
          >
            SSP1 (Low)
          </button>
          <button 
            className={`hud-tab ${scenario === 'SSP2' ? 'active' : ''}`}
            onClick={() => onChangeScenario('SSP2')}
            title="SSP2-4.5: Current trends, moderate carbon emissions."
          >
            SSP2 (Mid)
          </button>
          <button 
            className={`hud-tab ${scenario === 'SSP5' ? 'active' : ''}`}
            onClick={() => onChangeScenario('SSP5')}
            title="SSP5-8.5: High fossil fuel reliance, high carbon emissions."
          >
            SSP5 (High)
          </button>
        </div>
      </div>

      {/* Policy Interventions */}
      <div style={{ marginBottom: '25px', display: 'flex', flexDirection: 'column', gap: '15px' }}>
        
        {/* Slider 1: Fossil Phase Out */}
        <div className="hud-slider-container">
          <div className="hud-slider-label">
            <span style={{ display: 'flex', alignItems: 'center', gap: '5px' }}>
              <ShieldAlert size={12} color="var(--color-red)" />
              Fossil Fuel Phase Out
            </span>
            <span className="hud-slider-val">{policy.fossilPhaseOutYear}</span>
          </div>
          <input 
            type="range" 
            min="2025" 
            max="2100" 
            value={policy.fossilPhaseOutYear}
            className="hud-slider"
            onChange={(e) => handleSliderChange('fossilPhaseOutYear', parseInt(e.target.value))}
          />
          <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.65rem', color: 'var(--text-muted)', marginTop: '4px' }}>
            <span>Immediate (2025)</span>
            <span>No Action (2100)</span>
          </div>
        </div>

        {/* Slider 2: Renewable Share */}
        <div className="hud-slider-container">
          <div className="hud-slider-label">
            <span style={{ display: 'flex', alignItems: 'center', gap: '5px' }}>
              <Zap size={12} color="var(--color-cyan)" />
              Renewables Mix
            </span>
            <span className="hud-slider-val">{policy.renewableShare}%</span>
          </div>
          <input 
            type="range" 
            min="0" 
            max="100" 
            value={policy.renewableShare}
            className="hud-slider"
            onChange={(e) => handleSliderChange('renewableShare', parseInt(e.target.value))}
          />
        </div>

        {/* Slider 3: Reforestation Rate */}
        <div className="hud-slider-container">
          <div className="hud-slider-label">
            <span style={{ display: 'flex', alignItems: 'center', gap: '5px' }}>
              <Leaf size={12} color="var(--color-green)" />
              Global Reforestation
            </span>
            <span className="hud-slider-val">{policy.reforestationRate}%</span>
          </div>
          <input 
            type="range" 
            min="0" 
            max="100" 
            value={policy.reforestationRate}
            className="hud-slider"
            onChange={(e) => handleSliderChange('reforestationRate', parseInt(e.target.value))}
          />
        </div>
      </div>

      {/* Policy Score Evaluation Card */}
      <div 
        style={{ 
          background: 'rgba(255,255,255,0.01)', 
          border: '1px solid rgba(255,255,255,0.05)', 
          borderRadius: '8px', 
          padding: '12px',
          marginBottom: '25px',
          borderLeft: `4px solid ${rating.color}`
        }}
      >
        <div style={{ fontSize: '0.65rem', textTransform: 'uppercase', color: 'var(--text-secondary)' }}>
          MITIGATION INDEX SCORE
        </div>
        <div style={{ fontFamily: 'var(--font-mono)', fontSize: '1.25rem', fontWeight: 'bold', margin: '4px 0', color: rating.color }}>
          {rating.score} / 100
        </div>
        <div style={{ fontSize: '0.7rem', fontWeight: 600, color: 'var(--text-primary)' }}>
          {rating.text}
        </div>
      </div>

      {/* Timeline Controls */}
      <div style={{ marginTop: 'auto' }}>
        <div className="hud-slider-label">
          <span style={{ display: 'flex', alignItems: 'center', gap: '4px' }}>
            <Calendar size={12} />
            TIMELINE FOCUS
          </span>
        </div>
        
        {/* Play/Pause Control Bar */}
        <div className="time-controller">
          <button 
            className="hud-btn" 
            style={{ padding: '6px 12px' }}
            onClick={() => onTogglePlay(!isPlaying)}
          >
            {isPlaying ? <Pause size={14} fill="currentColor" /> : <Play size={14} fill="currentColor" />}
          </button>
          
          <div className="time-val">{currentYear}</div>
          
          <div style={{ display: 'flex', flexDirection: 'column', gap: '2px', marginLeft: 'auto' }}>
            <button 
              className="hud-btn" 
              style={{ padding: '2px 6px', fontSize: '0.6rem' }}
              disabled={playSpeed <= 200}
              onClick={() => onChangeSpeed(Math.max(200, playSpeed - 150))}
              title="Speed up simulation"
            >
              FAST
            </button>
            <button 
              className="hud-btn" 
              style={{ padding: '2px 6px', fontSize: '0.6rem' }}
              disabled={playSpeed >= 1200}
              onClick={() => onChangeSpeed(Math.min(1200, playSpeed + 150))}
              title="Slow down simulation"
            >
              SLOW
            </button>
          </div>
        </div>

        {/* Timeline Slider */}
        <div style={{ marginBottom: '15px' }}>
          <input 
            type="range" 
            min="2020" 
            max="2100" 
            value={currentYear}
            className="hud-slider"
            onChange={(e) => {
              onTogglePlay(false);
              onChangeYear(parseInt(e.target.value));
            }}
          />
          <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.65rem', color: 'var(--text-muted)', marginTop: '4px' }}>
            <span>2020</span>
            <span>2060</span>
            <span>2100</span>
          </div>
        </div>

        {/* Reset System Trigger */}
        <button 
          className="hud-btn" 
          style={{ width: '100%' }}
          onClick={handleReset}
        >
          <RotateCcw size={12} />
          Reset Simulation System
        </button>
      </div>
    </div>
  );
};
