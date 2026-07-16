import React, { useState } from 'react';
import { Flame, Wind, Droplets, ShieldAlert, Terminal, AlertTriangle } from 'lucide-react';

export interface ExtremeEvent {
  id: string;
  name: string;
  desc: string;
  icon: React.ReactNode;
  co2Offset: number; // ppm
  tempOffset: number; // °C
  seaLevelOffset: number; // cm
  color: string;
}

interface ExtremeEventsProps {
  activeDisasters: string[];
  onTriggerDisaster: (disasterId: string) => void;
  disasterLogs: string[];
}

export const extremeEvents: ExtremeEvent[] = [
  {
    id: 'methane_burp',
    name: 'Methane Hydrate Burp',
    desc: 'Sudden massive release of oceanic methane ice deposits.',
    icon: <Flame size={16} />,
    co2Offset: 25.0,
    tempOffset: 0.15,
    seaLevelOffset: 0,
    color: 'var(--color-amber)',
  },
  {
    id: 'mega_drought',
    name: 'Continental Mega-Drought',
    desc: 'Severe persistent drying across multiple mid-latitude basins.',
    icon: <Droplets size={16} />,
    co2Offset: 5.0,
    tempOffset: 0.35,
    seaLevelOffset: 0,
    color: 'var(--color-amber)',
  },
  {
    id: 'super_storm',
    name: 'Category 5 Super-Storm',
    desc: 'Extreme tropical storm surge impacting low-lying coastlines.',
    icon: <Wind size={16} />,
    co2Offset: 0,
    tempOffset: 0,
    seaLevelOffset: 12.0,
    color: 'var(--color-cyan)',
  },
  {
    id: 'amoc_collapse',
    name: 'AMOC Conveyor Collapse',
    desc: 'Shutdown of Atlantic ocean currents, accelerating warming in South.',
    icon: <ShieldAlert size={16} />,
    co2Offset: 15.0,
    tempOffset: 0.55,
    seaLevelOffset: 8.0,
    color: 'var(--color-red)',
  },
];

export const ExtremeEvents: React.FC<ExtremeEventsProps> = ({
  activeDisasters,
  onTriggerDisaster,
  disasterLogs,
}) => {
  const [activeTab, setActiveTab] = useState<'trigger' | 'console'>('trigger');

  return (
    <div className="hud-panel" style={{ minWidth: '320px' }}>
      <div className="hud-title">
        <AlertTriangle size={16} />
        Extreme Event Simulator
      </div>

      {/* Tabs */}
      <div className="hud-tabs">
        <button 
          className={`hud-tab ${activeTab === 'trigger' ? 'active' : ''}`}
          onClick={() => setActiveTab('trigger')}
        >
          EVENT CONTROL
        </button>
        <button 
          className={`hud-tab ${activeTab === 'console' ? 'active' : ''}`}
          onClick={() => setActiveTab('console')}
        >
          LOGS CONSOLE ({disasterLogs.length})
        </button>
      </div>

      {activeTab === 'trigger' ? (
        <div className="event-list">
          {extremeEvents.map((event) => {
            const isActive = activeDisasters.includes(event.id);
            
            return (
              <div 
                key={event.id}
                className="event-card"
                style={{ 
                  borderColor: isActive ? event.color : '',
                  background: isActive ? 'rgba(255, 255, 255, 0.03)' : ''
                }}
                onClick={() => onTriggerDisaster(event.id)}
              >
                <div 
                  className="event-icon-container"
                  style={{ 
                    color: isActive ? event.color : 'var(--text-secondary)',
                    background: isActive ? 'rgba(255,255,255,0.05)' : ''
                  }}
                >
                  {event.icon}
                </div>
                <div className="event-info">
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                    <span style={{ fontSize: '0.8rem', fontWeight: 600, color: isActive ? event.color : 'var(--text-primary)' }}>
                      {event.name}
                    </span>
                    {isActive && (
                      <span 
                        style={{ 
                          fontSize: '0.55rem', 
                          fontWeight: 'bold', 
                          padding: '1px 4px', 
                          borderRadius: '3px',
                          border: `1px solid ${event.color}`,
                          color: event.color
                        }}
                      >
                        SIMULATED
                      </span>
                    )}
                  </div>
                  <div className="event-desc">{event.desc}</div>
                  
                  {/* Event impacts telemetry details */}
                  <div 
                    style={{ 
                      display: 'flex', 
                      gap: '8px', 
                      marginTop: '6px', 
                      fontSize: '0.6rem', 
                      fontFamily: 'var(--font-mono)',
                      color: 'var(--text-muted)' 
                    }}
                  >
                    {event.tempOffset > 0 && <span>TEMP: +{event.tempOffset}°C</span>}
                    {event.co2Offset > 0 && <span>CO2: +{event.co2Offset}ppm</span>}
                    {event.seaLevelOffset > 0 && <span>SLR: +{event.seaLevelOffset}cm</span>}
                  </div>
                </div>
              </div>
            );
          })}
        </div>
      ) : (
        /* Monospace Logs Terminal */
        <div 
          style={{ 
            background: '#020408',
            border: '1px solid rgba(0, 229, 255, 0.1)',
            borderRadius: '8px',
            padding: '12px',
            fontFamily: 'var(--font-mono)',
            fontSize: '0.7rem',
            lineHeight: '1.4',
            height: '240px',
            overflowY: 'auto',
            display: 'flex',
            flexDirection: 'column-reverse', // Scroll from bottom
            gap: '8px',
            color: 'var(--color-cyan)',
            boxShadow: 'inset 0 0 10px rgba(0, 0, 0, 0.8)'
          }}
        >
          {disasterLogs.length === 0 ? (
            <div style={{ color: 'var(--text-muted)', textAlign: 'center', marginTop: '80px' }}>
              <Terminal size={24} style={{ marginBottom: '8px', opacity: 0.5 }} />
              <div>CONSOLE READY: NO EVENT Telemetry LOGGED</div>
            </div>
          ) : (
            disasterLogs.slice().reverse().map((log, idx) => (
              <div 
                key={idx} 
                style={{ 
                  borderLeft: '2px solid rgba(0, 229, 255, 0.3)',
                  paddingLeft: '8px',
                  whiteSpace: 'pre-wrap'
                }}
              >
                {log}
              </div>
            ))
          )}
        </div>
      )}

      {/* Info Warning card at bottom */}
      <div 
        style={{ 
          background: 'rgba(255, 51, 102, 0.02)', 
          border: '1px solid rgba(255, 51, 102, 0.1)',
          borderRadius: '8px',
          padding: '10px 12px',
          fontSize: '0.7rem',
          color: 'var(--text-secondary)',
          display: 'flex',
          gap: '8px',
          alignItems: 'flex-start',
          marginTop: 'auto'
        }}
      >
        <ShieldAlert size={14} color="var(--color-red)" style={{ flexShrink: 0, marginTop: '1px' }} />
        <div>
          <span style={{ fontWeight: 'bold', color: 'var(--text-primary)' }}>SHOCK ENGINE NOTE:</span>{' '}
          Disasters compound global feedback loops immediately. Multiple shocks can accelerate tipping point cascades.
        </div>
      </div>
    </div>
  );
};
