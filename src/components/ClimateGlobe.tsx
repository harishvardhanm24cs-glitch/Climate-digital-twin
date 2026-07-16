import React, { useState, useEffect, useRef } from 'react';
import { geoOrthographic, geoPath, geoGraticule } from 'd3-geo';
import { feature } from 'topojson-client';
import { Globe, RotateCw, AlertTriangle } from 'lucide-react';
import { regionalHotspots } from '../utils/simulation';
import type { SimulationResults, RegionalHotspot } from '../utils/simulation';

interface ClimateGlobeProps {
  currentResult: SimulationResults;
  selectedHotspot: RegionalHotspot | null;
  onSelectHotspot: (hotspot: RegionalHotspot | null) => void;
}

export const ClimateGlobe: React.FC<ClimateGlobeProps> = ({
  currentResult,
  selectedHotspot,
  onSelectHotspot,
}) => {
  const [worldData, setWorldData] = useState<any>(null);
  const [rotation, setRotation] = useState<[number, number]>([0, -15]);
  const [isRotating, setIsRotating] = useState<boolean>(true);
  const [dragStart, setDragStart] = useState<{ x: number; y: number } | null>(null);
  const [dragStartRotation, setDragStartRotation] = useState<[number, number] | null>(null);
  const [loadError, setLoadError] = useState<boolean>(false);
  const [hoveredHotspot, setHoveredHotspot] = useState<RegionalHotspot | null>(null);
  
  const containerRef = useRef<HTMLDivElement>(null);
  const requestRef = useRef<number | null>(null);

  // Fetch geographical topology data
  useEffect(() => {
    fetch('https://cdn.jsdelivr.net/npm/world-atlas@2/land-110m.json')
      .then((res) => {
        if (!res.ok) throw new Error('Network error');
        return res.json();
      })
      .then((data) => {
        const land = feature(data, data.objects.land);
        setWorldData(land);
      })
      .catch((err) => {
        console.error('Failed to load globe geometry:', err);
        setLoadError(true);
      });
  }, []);

  // Auto-rotate the globe
  useEffect(() => {
    const animate = () => {
      if (isRotating && !dragStart) {
        setRotation((prev) => [prev[0] + 0.18, prev[1]]);
      }
      requestRef.current = requestAnimationFrame(animate);
    };

    requestRef.current = requestAnimationFrame(animate);
    return () => {
      if (requestRef.current) cancelAnimationFrame(requestRef.current);
    };
  }, [isRotating, dragStart]);

  // Center on hotspot when selected
  useEffect(() => {
    if (selectedHotspot) {
      // Smoothly transition rotation to the hotspot coordinate
      // D3 geo projection uses [longitude, latitude] but negated for centering
      setIsRotating(false);
      setRotation([-selectedHotspot.lng, -selectedHotspot.lat]);
    }
  }, [selectedHotspot]);

  // Mouse Drag handlers for manual rotation
  const handleMouseDown = (e: React.MouseEvent<HTMLDivElement>) => {
    setDragStart({ x: e.clientX, y: e.clientY });
    setDragStartRotation([...rotation]);
  };

  const handleMouseMove = (e: React.MouseEvent<HTMLDivElement>) => {
    if (!dragStart || !dragStartRotation) return;
    
    const dx = e.clientX - dragStart.x;
    const dy = e.clientY - dragStart.y;
    
    // Convert drag pixel offset to rotation degrees
    const sensitivity = 0.35;
    const newLambda = dragStartRotation[0] + dx * sensitivity;
    const newPhi = Math.max(-60, Math.min(60, dragStartRotation[1] - dy * sensitivity));
    
    setRotation([newLambda, newPhi]);
  };

  const handleMouseUp = () => {
    setDragStart(null);
    setDragStartRotation(null);
  };

  // SVG Globe dimensions
  const width = 360;
  const height = 360;
  const radius = width / 2 - 10;

  // Set up D3 geo projection
  const projection = geoOrthographic()
    .translate([width / 2, height / 2])
    .scale(radius)
    .clipAngle(90)
    .rotate(rotation);

  const pathGenerator = geoPath().projection(projection);
  const graticuleGenerator = geoGraticule();

  // Determine globe color dynamic theme based on temperature anomaly
  const getDynamicTheme = () => {
    const temp = currentResult.tempAnomaly;
    if (temp < 1.5) {
      return {
        glow: 'rgba(0, 229, 255, 0.15)',
        land: 'rgba(0, 229, 255, 0.25)',
        landStroke: 'rgba(0, 229, 255, 0.5)',
        sea: 'rgba(6, 15, 33, 0.7)',
        graticule: 'rgba(0, 229, 255, 0.08)',
      };
    } else if (temp < 2.5) {
      return {
        glow: 'rgba(255, 170, 0, 0.2)',
        land: 'rgba(255, 170, 0, 0.35)',
        landStroke: 'rgba(255, 170, 0, 0.6)',
        sea: 'rgba(15, 12, 6, 0.7)',
        graticule: 'rgba(255, 170, 0, 0.1)',
      };
    } else {
      return {
        glow: 'rgba(255, 51, 102, 0.25)',
        land: 'rgba(255, 51, 102, 0.45)',
        landStroke: 'rgba(255, 51, 102, 0.75)',
        sea: 'rgba(20, 6, 12, 0.7)',
        graticule: 'rgba(255, 51, 102, 0.12)',
      };
    }
  };

  const theme = getDynamicTheme();

  return (
    <div className="hud-panel" style={{ flex: 1, minHeight: '420px' }}>
      <div className="hud-title">
        <Globe size={16} />
        Digital Twin Globe Telemetry
        <div style={{ marginLeft: 'auto', display: 'flex', alignItems: 'center', gap: '8px' }}>
          <button 
            className="hud-btn" 
            style={{ padding: '2px 8px', fontSize: '0.65rem' }}
            onClick={() => setIsRotating(!isRotating)}
          >
            <RotateCw size={10} className={isRotating ? 'spin-anim' : ''} />
            {isRotating ? 'PAUSE ROTATION' : 'AUTO SPIN'}
          </button>
        </div>
      </div>

      <div 
        ref={containerRef}
        className="globe-container"
        onMouseDown={handleMouseDown}
        onMouseMove={handleMouseMove}
        onMouseUp={handleMouseUp}
        onMouseLeave={handleMouseUp}
      >
        {/* Custom Scan Line Overlay */}
        <div className="hud-scanline" />
        <div className="scan-bar" />
        
        {/* Decorative Compass Ring */}
        <div className="compass-ring" />

        {/* SVG Render */}
        <svg 
          width={width} 
          height={height} 
          className="globe-svg"
          style={{ filter: `drop-shadow(0 0 25px ${theme.glow})` }}
        >
          <defs>
            {/* Ambient Back Glow */}
            <radialGradient id="globe-glow" cx="50%" cy="50%" r="50%">
              <stop offset="70%" stopColor={theme.sea} />
              <stop offset="100%" stopColor="#060913" />
            </radialGradient>
            {/* Hotspot Pulse */}
            <radialGradient id="hotspot-pulse" cx="50%" cy="50%" r="50%">
              <stop offset="0%" stopColor="rgba(255,255,255,0.8)" />
              <stop offset="40%" stopColor="var(--color-cyan)" />
              <stop offset="100%" stopColor="rgba(0,229,255,0)" />
            </radialGradient>
          </defs>

          {/* Ocean sphere background */}
          <circle 
            cx={width / 2} 
            cy={height / 2} 
            r={radius} 
            fill="url(#globe-glow)" 
            stroke="rgba(0, 229, 255, 0.15)"
            strokeWidth="1"
          />

          {/* Graticule (Long/Lat Grid) */}
          <path
            d={pathGenerator(graticuleGenerator()) || ''}
            fill="none"
            stroke={theme.graticule}
            strokeWidth="0.5"
          />

          {/* Landmasses */}
          {worldData ? (
            <path
              d={pathGenerator(worldData) || ''}
              fill={theme.land}
              stroke={theme.landStroke}
              strokeWidth="0.8"
              style={{ transition: 'fill 0.8s ease, stroke 0.8s ease' }}
            />
          ) : loadError ? (
            // Simple mockup shapes if fetch fails (vector indicators)
            <g>
              <text 
                x={width / 2} 
                y={height / 2 + 50} 
                fill="var(--text-muted)" 
                fontSize="10" 
                textAnchor="middle"
                fontFamily="var(--font-mono)"
              >
                GRID SCAN ACTIVE: OFFLINE MODE
              </text>
            </g>
          ) : (
            <text 
              x={width / 2} 
              y={height / 2} 
              fill="var(--color-cyan)" 
              fontSize="12" 
              textAnchor="middle"
              fontFamily="var(--font-mono)"
            >
              SCANNING GLOBE TOPOLOGY...
            </text>
          )}

          {/* Tipping Point Hotspots */}
          {regionalHotspots.map((hotspot) => {
            const projected = projection([hotspot.lng, hotspot.lat]);
            // If point is on the back of the globe, projected is null or out of view
            if (!projected) return null;
            
            // Check if projected point is visible on the visible hemisphere
            // By testing distance from center
            const [x, y] = projected;
            const dx = x - width / 2;
            const dy = y - height / 2;
            const isVisible = Math.sqrt(dx * dx + dy * dy) < radius - 3;
            
            if (!isVisible) return null;

            const isSelected = selectedHotspot?.id === hotspot.id;
            const status = hotspot.status(currentResult);
            const statusColor = `var(--color-${status})`;
            const statusGlow = `var(--glow-${status})`;

            return (
              <g 
                key={hotspot.id}
                transform={`translate(${x}, ${y})`}
                style={{ cursor: 'pointer' }}
                onClick={(e) => {
                  e.stopPropagation();
                  onSelectHotspot(isSelected ? null : hotspot);
                }}
                onMouseEnter={() => setHoveredHotspot(hotspot)}
                onMouseLeave={() => setHoveredHotspot(null)}
              >
                {/* Large outer pulse indicator */}
                <circle 
                  cx={0} 
                  cy={0} 
                  r={isSelected ? 14 : 8} 
                  fill="none" 
                  stroke={statusColor} 
                  strokeWidth="1.5"
                  opacity={isSelected ? 0.9 : 0.6}
                  style={{ 
                    animation: 'pulse-glow 1.5s infinite',
                    boxShadow: statusGlow 
                  }}
                />
                
                {/* Solid center dot */}
                <circle 
                  cx={0} 
                  cy={0} 
                  r={isSelected ? 5 : 3.5} 
                  fill={statusColor} 
                />

                {/* Hotspot identifier label */}
                {hoveredHotspot?.id === hotspot.id && (
                  <g transform="translate(0, -18)">
                    <rect 
                      x={-60} 
                      y={-14} 
                      width={120} 
                      height={18} 
                      rx={4} 
                      fill="rgba(6, 9, 19, 0.9)" 
                      stroke={statusColor} 
                      strokeWidth="1"
                    />
                    <text 
                      x={0} 
                      y={-2} 
                      fill="var(--text-primary)" 
                      fontSize="9" 
                      fontWeight="bold"
                      textAnchor="middle"
                      fontFamily="var(--font-sans)"
                    >
                      {hotspot.name}
                    </text>
                  </g>
                )}
              </g>
            );
          })}
        </svg>
      </div>

      {/* Grid Coordinates Info Panel at bottom */}
      <div 
        style={{ 
          marginTop: 'auto', 
          display: 'grid', 
          gridTemplateColumns: '1fr 1fr', 
          gap: '15px', 
          background: 'rgba(0, 229, 255, 0.02)', 
          border: '1px solid rgba(0, 229, 255, 0.08)',
          borderRadius: '8px',
          padding: '10px 15px',
          fontFamily: 'var(--font-mono)',
          fontSize: '0.75rem'
        }}
      >
        <div>
          <span style={{ color: 'var(--text-muted)' }}>ROTATION L:</span>{' '}
          <span style={{ color: 'var(--color-cyan)', fontWeight: 'bold' }}>
            {Math.round(rotation[0])}°
          </span>
        </div>
        <div>
          <span style={{ color: 'var(--text-muted)' }}>LATITUDE P:</span>{' '}
          <span style={{ color: 'var(--color-cyan)', fontWeight: 'bold' }}>
            {Math.round(rotation[1])}°
          </span>
        </div>
        <div style={{ gridColumn: 'span 2', display: 'flex', alignItems: 'center', gap: '5px' }}>
          <span style={{ color: 'var(--text-muted)' }}>THERMAL ANOMALY:</span>{' '}
          <span style={{ 
            color: currentResult.tempAnomaly < 1.5 ? 'var(--color-green)' : currentResult.tempAnomaly < 2.5 ? 'var(--color-amber)' : 'var(--color-red)', 
            fontWeight: 'bold',
            display: 'flex',
            alignItems: 'center',
            gap: '4px'
          }}>
            +{currentResult.tempAnomaly}°C
            {currentResult.tempAnomaly >= 2.0 && <AlertTriangle size={12} />}
          </span>
        </div>
      </div>

      {/* Selected Hotspot Description Floating Card */}
      {selectedHotspot && (
        <div 
          className="map-tooltip" 
          style={{ 
            position: 'absolute', 
            bottom: '130px', 
            left: '20px', 
            right: '20px',
            pointerEvents: 'auto',
            border: `1px solid var(--color-${selectedHotspot.status(currentResult)})`,
            boxShadow: `var(--glow-${selectedHotspot.status(currentResult)})`
          }}
        >
          <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '4px', fontWeight: 'bold' }}>
            <span>{selectedHotspot.name} Twin Connected</span>
            <span style={{ color: `var(--color-${selectedHotspot.status(currentResult)})` }}>
              {selectedHotspot.getValue(currentResult)}
            </span>
          </div>
          <p style={{ color: 'var(--text-secondary)', fontSize: '0.7rem', lineHeight: '1.3' }}>
            {selectedHotspot.description}
          </p>
          <button 
            className="hud-btn" 
            style={{ 
              width: '100%', 
              fontSize: '0.65rem', 
              padding: '2px 0', 
              marginTop: '8px', 
              borderColor: `var(--color-${selectedHotspot.status(currentResult)})`,
              color: `var(--color-${selectedHotspot.status(currentResult)})`
            }}
            onClick={() => onSelectHotspot(null)}
          >
            DISCONNECT TELEMETRY
          </button>
        </div>
      )}
    </div>
  );
};

// Global styles inject for rotation spin animation
const styleSheet = document.createElement("style");
styleSheet.innerText = `
  @keyframes spin-clockwise {
    0% { transform: rotate(0deg); }
    100% { transform: rotate(360deg); }
  }
  .spin-anim {
    animation: spin-clockwise 4s linear infinite;
  }
`;
document.head.appendChild(styleSheet);
