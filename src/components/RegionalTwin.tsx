import React from 'react';
import { Eye, ShieldCheck, Sun, AlertOctagon } from 'lucide-react';
import { regionalHotspots } from '../utils/simulation';
import type { SimulationResults, RegionalHotspot } from '../utils/simulation';

interface RegionalTwinProps {
  currentResult: SimulationResults;
  selectedHotspot: RegionalHotspot | null;
  onSelectHotspot: (hotspot: RegionalHotspot | null) => void;
}

export const RegionalTwin: React.FC<RegionalTwinProps> = ({
  currentResult,
  selectedHotspot,
  onSelectHotspot,
}) => {
  const activeHotspot = selectedHotspot || regionalHotspots[0];
  const status = activeHotspot.status(currentResult);
  
  // Render specific biome visual schema
  const renderBiomeVisual = () => {
    switch (activeHotspot.id) {
      case 'amazon': {
        const health = currentResult.amazonHealthPct;
        const color = health > 70 ? 'var(--color-green)' : health > 40 ? 'var(--color-amber)' : 'var(--color-red)';
        
        return (
          <svg viewBox="0 0 200 120" style={{ width: '100%', height: '120px' }}>
            {/* Canopy shape 1 */}
            <path d="M40 90 C30 70, 50 40, 70 50 C80 30, 110 30, 120 50 C140 40, 160 60, 150 95 Z" fill={color} opacity="0.15" />
            
            {/* Draw a few tree vectors */}
            {[50, 80, 110, 140].map((x, idx) => {
              const heightOffset = idx % 2 === 0 ? 10 : 0;
              const y = 90 - heightOffset;
              return (
                <g key={x} transform={`translate(${x}, ${y})`}>
                  {/* Trunk */}
                  <rect x="-3" y="0" width="6" height="20" fill="#5c4033" />
                  {/* Leaves */}
                  <polygon points="0,-25 -18,2 -5,2 0,-25" fill={color} />
                  <polygon points="0,-25 5,2 18,2 0,-25" fill={color} />
                  <circle cx="0" cy="-12" r="10" fill={color} opacity="0.85" />
                </g>
              );
            })}
            
            {/* Ground */}
            <rect x="10" y="105" width="180" height="4" fill="#3d2c1f" rx="2" />
            
            {/* Collapsing particles / Fire indicators */}
            {currentResult.isTippingPointTriggered.amazonCollapse && (
              <g>
                {[...Array(5)].map((_, i) => (
                  <circle 
                    key={i} 
                    cx={40 + i * 30 + Math.sin(i * 10) * 10} 
                    cy={50 + Math.cos(i * 5) * 15} 
                    r="2.5" 
                    fill="var(--color-red)" 
                    style={{ animation: 'pulse-glow 1s infinite', animationDelay: `${i * 0.2}s` }}
                  />
                ))}
                <text x="100" y="25" fill="var(--color-red)" fontSize="8" textAnchor="middle" fontWeight="bold" fontFamily="var(--font-mono)">
                  WARNING: ECOSYSTEM COLLAPSE CASCADE
                </text>
              </g>
            )}
          </svg>
        );
      }
      
      case 'arctic': {
        const iceCoverage = 100 - currentResult.albedoFeedbackPct;
        const iceRadius = Math.max(10, (iceCoverage / 100) * 45);
        
        return (
          <svg viewBox="0 0 200 120" style={{ width: '100%', height: '120px' }}>
            {/* Ocean background */}
            <rect x="10" y="10" width="180" height="100" fill="rgba(6, 40, 85, 0.4)" rx="6" />
            
            {/* Graticule grid */}
            <line x1="10" y1="60" x2="190" y2="60" stroke="rgba(0, 229, 255, 0.05)" />
            <line x1="100" y1="10" x2="100" y2="110" stroke="rgba(0, 229, 255, 0.05)" />
            
            {/* Melting Ice Cap */}
            <circle 
              cx="100" 
              cy="60" 
              r={iceRadius} 
              fill="#ffffff" 
              stroke="var(--color-cyan)" 
              strokeWidth="1.5"
              opacity="0.85" 
              style={{ transition: 'r 0.5s ease' }}
            />
            {/* Heat radiation arrows */}
            {currentResult.albedoFeedbackPct > 50 && (
              <g>
                <path d="M 30,30 L 50,45" stroke="var(--color-red)" strokeWidth="1.5" markerEnd="url(#arrow)" />
                <path d="M 170,30 L 150,45" stroke="var(--color-red)" strokeWidth="1.5" markerEnd="url(#arrow)" />
                <text x="100" y="25" fill="var(--color-red)" fontSize="7.5" textAnchor="middle" fontWeight="bold" fontFamily="var(--font-mono)">
                  ALBEDO FALLBACK: EXTRA ABSORPTION
                </text>
              </g>
            )}
          </svg>
        );
      }
      
      case 'siberia': {
        const isThawing = currentResult.isTippingPointTriggered.permafrostMelt;
        
        return (
          <svg viewBox="0 0 200 120" style={{ width: '100%', height: '120px' }}>
            {/* Ground Layers */}
            <rect x="10" y="70" width="180" height="40" fill={isThawing ? '#4a3319' : '#1f2937'} rx="4" />
            <rect x="10" y="40" width="180" height="30" fill={isThawing ? '#6b4c27' : '#374151'} />
            
            {/* Core Frost patterns (represented as white dashes) */}
            {!isThawing && (
              <g stroke="#93c5fd" strokeWidth="1.5" strokeDasharray="3,3">
                <line x1="30" y1="55" x2="60" y2="55" />
                <line x1="80" y1="55" x2="120" y2="55" />
                <line x1="140" y1="55" x2="170" y2="55" />
                <line x1="40" y1="85" x2="80" y2="85" />
                <line x1="110" y1="85" x2="160" y2="85" />
              </g>
            )}
            
            {/* Methane escaping bubbles */}
            {isThawing && (
              <g>
                {[...Array(6)].map((_, i) => (
                  <circle 
                    key={i} 
                    cx={30 + i * 28 + Math.sin(i * 5) * 5} 
                    cy={80 - i * 8 - (currentResult.year % 5) * 4} 
                    r={2 + (i % 2)} 
                    fill="var(--color-amber)" 
                    opacity={0.7}
                  />
                ))}
                <text x="100" y="25" fill="var(--color-amber)" fontSize="8" textAnchor="middle" fontWeight="bold" fontFamily="var(--font-mono)">
                  OUTGASSING: CH4 RELEASE ACTIVE
                </text>
              </g>
            )}
            {/* Surface Grass */}
            <rect x="10" y="38" width="180" height="4" fill={isThawing ? '#4b5320' : '#1e3a1e'} rx="1" />
          </svg>
        );
      }
      
      case 'venice': {
        const heightMultiplier = Math.min(45, (currentResult.seaLevelRiseCm / 100) * 45);
        const moseActive = currentResult.seaLevelRiseCm > 35;
        
        return (
          <svg viewBox="0 0 200 120" style={{ width: '100%', height: '120px' }}>
            {/* Sky */}
            <rect x="10" y="10" width="180" height="100" fill="rgba(0, 0, 0, 0.2)" rx="4" />
            
            {/* Venice Buildings */}
            <g fill="rgba(255, 255, 255, 0.15)">
              <rect x="25" y="45" width="20" height="45" />
              <polygon points="25,45 35,30 45,45" />
              <rect x="50" y="55" width="35" height="35" />
              {/* Palace columns mockup */}
              <rect x="55" y="70" width="25" height="20" fill="rgba(0, 229, 255, 0.05)" />
            </g>

            {/* Lagoon Water Base */}
            <rect x="10" y="90" width="180" height="20" fill="#0c4a60" opacity="0.8" />
            
            {/* Flooded Water Overlay rising */}
            <rect 
              x="10" 
              y={90 - heightMultiplier} 
              width="180" 
              height={20 + heightMultiplier} 
              fill="#00e5ff" 
              opacity="0.3" 
              style={{ transition: 'y 0.5s ease, height 0.5s ease' }}
            />
            
            {/* MOSE Flood Barrier Gates */}
            <g transform="translate(115, 90)">
              {/* Pivot foundation */}
              <circle cx="0" cy="0" r="4" fill="#64748b" />
              {/* Barrier arm */}
              <line 
                x1="0" 
                y1="0" 
                x2={moseActive ? "-20" : "-10"} 
                y2={moseActive ? "-25" : "5"} 
                stroke={moseActive ? "var(--color-green)" : "var(--color-red)"} 
                strokeWidth="4" 
                strokeLinecap="round"
                style={{ transition: 'all 0.8s ease' }}
              />
            </g>

            <text x="135" y="102" fill="var(--text-primary)" fontSize="6" fontFamily="var(--font-mono)">
              MOSE BARRIER:
            </text>
            <text 
              x="135" 
              y="110" 
              fill={moseActive ? "var(--color-green)" : "var(--color-red)"} 
              fontSize="6.5" 
              fontWeight="bold" 
              fontFamily="var(--font-mono)"
            >
              {moseActive ? 'DEPLOYED (ACTIVE)' : 'OPEN (STBY)'}
            </text>
            
            {currentResult.seaLevelRiseCm > 60 && (
              <text x="100" y="22" fill="var(--color-red)" fontSize="8" textAnchor="middle" fontWeight="bold" fontFamily="var(--font-mono)">
                CRITICAL FLOODING IN ACQUA ALTA
              </text>
            )}
          </svg>
        );
      }
      
      default:
        return null;
    }
  };

  return (
    <div className="hud-panel" style={{ minWidth: '340px' }}>
      <div className="hud-title">
        <Eye size={16} />
        Vulnerable Regional Twins
      </div>

      {/* Selector List */}
      <div style={{ display: 'flex', flexDirection: 'column', gap: '8px', marginBottom: '20px' }}>
        {regionalHotspots.map((hotspot) => {
          const isSelected = activeHotspot.id === hotspot.id;
          const status = hotspot.status(currentResult);
          
          return (
            <div 
              key={hotspot.id}
              className={`event-card ${isSelected ? 'active' : ''}`}
              style={{ 
                background: isSelected ? 'rgba(0, 229, 255, 0.05)' : '',
                borderColor: isSelected ? 'var(--color-cyan)' : 'rgba(255, 255, 255, 0.05)',
                padding: '8px 12px'
              }}
              onClick={() => onSelectHotspot(hotspot)}
            >
              <div 
                className="status-indicator" 
                style={{ 
                  backgroundColor: `var(--color-${status})`,
                  boxShadow: `var(--glow-${status})`,
                  flexShrink: 0
                }} 
              />
              <div className="event-info">
                <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                  <span style={{ fontSize: '0.8rem', fontWeight: 600 }}>{hotspot.name}</span>
                  <span style={{ 
                    fontFamily: 'var(--font-mono)', 
                    fontSize: '0.75rem', 
                    color: `var(--color-${status})`,
                    fontWeight: 'bold' 
                  }}>
                    {hotspot.getValue(currentResult)}
                  </span>
                </div>
              </div>
            </div>
          );
        })}
      </div>

      {/* Simulation Screen Graphic */}
      <div 
        style={{ 
          background: 'rgba(0, 0, 0, 0.3)', 
          border: '1px solid rgba(0, 229, 255, 0.1)', 
          borderRadius: '8px',
          padding: '10px',
          position: 'relative',
          overflow: 'hidden',
          marginBottom: '20px'
        }}
      >
        <div style={{ 
          position: 'absolute', 
          top: '5px', 
          left: '10px', 
          fontFamily: 'var(--font-mono)', 
          fontSize: '0.55rem', 
          color: 'var(--color-cyan)',
          letterSpacing: '0.05em'
        }}>
          REGION DIGITAL FEED // TELEMETRY SCAN
        </div>
        
        {/* Dynamic SVG Schematic Render */}
        <div style={{ marginTop: '12px' }}>
          {renderBiomeVisual()}
        </div>
      </div>

      {/* Diagnostic data readings */}
      <div 
        style={{ 
          background: 'rgba(255,255,255,0.01)', 
          border: '1px solid rgba(255,255,255,0.05)', 
          borderRadius: '8px', 
          padding: '12px',
          display: 'flex',
          flexDirection: 'column',
          gap: '8px',
          fontSize: '0.75rem'
        }}
      >
        <div style={{ display: 'flex', justifyContent: 'space-between' }}>
          <span style={{ color: 'var(--text-secondary)' }}>Focus Coordinate:</span>
          <span style={{ fontFamily: 'var(--font-mono)', color: 'var(--color-cyan)' }}>
            {activeHotspot.lat}°N, {activeHotspot.lng}°E
          </span>
        </div>
        <div style={{ display: 'flex', justifyContent: 'space-between' }}>
          <span style={{ color: 'var(--text-secondary)' }}>Status Level:</span>
          <span style={{ 
            color: `var(--color-${status})`, 
            fontWeight: 'bold', 
            textTransform: 'uppercase',
            display: 'flex',
            alignItems: 'center',
            gap: '4px'
          }}>
            {status === 'green' ? <ShieldCheck size={12} /> : status === 'amber' ? <Sun size={12} /> : <AlertOctagon size={12} />}
            {status === 'green' ? 'Stable' : status === 'amber' ? 'Stressed' : 'Critical'}
          </span>
        </div>
        
        <div style={{ borderTop: '1px dashed rgba(255,255,255,0.08)', paddingTop: '8px', marginTop: '2px', color: 'var(--text-secondary)', fontSize: '0.7rem', lineHeight: '1.4' }}>
          {activeHotspot.description}
        </div>
      </div>
    </div>
  );
};
