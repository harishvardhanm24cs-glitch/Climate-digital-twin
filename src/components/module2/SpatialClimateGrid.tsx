import React, { useState, useCallback } from 'react';

// Tamil Nadu 0.25° grid bounds
const TN_LAT_MIN = 8.0, TN_LAT_MAX = 13.5;
const TN_LON_MIN = 76.0, TN_LON_MAX = 80.5;
const RESOLUTION = 0.25;

interface GridCellData {
  grid_id: string;
  latitude: number;
  longitude: number;
  rainfall_mm: number;
  max_temperature_c: number;
  min_temperature_c: number;
  status: 'CURRENT' | 'WARNING' | 'CRITICAL';
}

// Generate synthetic Tamil Nadu grid for demo
function buildGridCells(): GridCellData[] {
  const cells: GridCellData[] = [];
  let seed = 42;
  const rand = () => { seed = (seed * 1664525 + 1013904223) & 0xffffffff; return (seed >>> 0) / 0xffffffff; };

  let lat = TN_LAT_MIN;
  while (Math.round(lat * 100) / 100 <= TN_LAT_MAX) {
    let lon = TN_LON_MIN;
    while (Math.round(lon * 100) / 100 <= TN_LON_MAX) {
      const rain = Math.round(rand() * 80 * 10) / 10;
      const maxT = Math.round((28 + rand() * 14) * 10) / 10;
      const minT = Math.round((20 + rand() * 10) * 10) / 10;
      const risk = rand() * 3;
      const status: GridCellData['status'] = risk >= 2.5 ? 'CRITICAL' : risk >= 1.5 ? 'WARNING' : 'CURRENT';
      cells.push({
        grid_id: `TN_${Math.round(lat * 100).toString().padStart(4, '0')}_${Math.round(lon * 100).toString().padStart(4, '0')}`,
        latitude: Math.round(lat * 100) / 100,
        longitude: Math.round(lon * 100) / 100,
        rainfall_mm: rain,
        max_temperature_c: maxT,
        min_temperature_c: minT,
        status,
      });
      lon += RESOLUTION;
    }
    lat += RESOLUTION;
  }
  return cells;
}

const GRID_CELLS = buildGridCells();

// Map viewport dimensions
const SVG_W = 520, SVG_H = 580;
const PAD = 24;

function latToY(lat: number) {
  return SVG_H - PAD - ((lat - TN_LAT_MIN) / (TN_LAT_MAX - TN_LAT_MIN)) * (SVG_H - PAD * 2);
}
function lonToX(lon: number) {
  return PAD + ((lon - TN_LON_MIN) / (TN_LON_MAX - TN_LON_MIN)) * (SVG_W - PAD * 2);
}

const cellW = ((SVG_W - PAD * 2) / ((TN_LON_MAX - TN_LON_MIN) / RESOLUTION)) * 0.9;
const cellH = ((SVG_H - PAD * 2) / ((TN_LAT_MAX - TN_LAT_MIN) / RESOLUTION)) * 0.9;

function cellFill(cell: GridCellData, layer: string): string {
  if (layer === 'rainfall') {
    const v = Math.min(cell.rainfall_mm / 80, 1);
    const b = Math.round(55 + v * 200);
    return `rgba(0, ${Math.round(80 + v * 120)}, ${b}, 0.75)`;
  }
  if (layer === 'temperature') {
    const v = Math.min((cell.max_temperature_c - 28) / 14, 1);
    return `rgba(${Math.round(100 + v * 155)}, ${Math.round(80 * (1 - v))}, 30, 0.75)`;
  }
  // status layer
  if (cell.status === 'CRITICAL') return 'rgba(231,76,60,0.80)';
  if (cell.status === 'WARNING') return 'rgba(230,126,34,0.80)';
  return 'rgba(39,174,96,0.70)';
}

type LayerKey = 'status' | 'rainfall' | 'temperature';

export const SpatialClimateGrid: React.FC = () => {
  const [hoveredCell, setHoveredCell] = useState<GridCellData | null>(null);
  const [layer, setLayer] = useState<LayerKey>('status');
  const [zoom, setZoom] = useState(1);

  const handleMouseEnter = useCallback((cell: GridCellData) => setHoveredCell(cell), []);
  const handleMouseLeave = useCallback(() => setHoveredCell(null), []);

  return (
    <div className="min-h-screen bg-[#08111F] text-slate-100 p-6 font-sans antialiased">
      {/* Header */}
      <header className="mb-6 flex flex-col md:flex-row md:items-center justify-between border-b border-slate-800 pb-5">
        <div>
          <div className="flex items-center space-x-3 mb-1">
            <span className="px-2.5 py-1 rounded bg-cyan-500/10 text-cyan-400 border border-cyan-500/30 text-xs font-bold uppercase tracking-widest">
              Module 2 – Phase 2.2
            </span>
            <span className="text-xs text-slate-400">Spatial Climate Grid • Digital Twin</span>
          </div>
          <h1 className="text-2xl md:text-3xl font-extrabold tracking-tight text-slate-100">
            Tamil Nadu Climate Grid Map
          </h1>
          <p className="text-xs text-slate-400 mt-0.5">
            0.25° WGS84 EPSG:4326 Mesh · {GRID_CELLS.length} Grid Cells · PostGIS Geometry(Point, 4326)
          </p>
        </div>
        <div className="mt-4 md:mt-0">
          <span className="inline-flex items-center px-3 py-1.5 rounded-lg bg-emerald-950/80 border border-emerald-800/60 text-emerald-400 text-xs font-semibold">
            <span className="w-2 h-2 rounded-full bg-emerald-400 mr-2 animate-pulse" />
            Spatial Twin Active · v2.2.0
          </span>
        </div>
      </header>

      {/* Metrics Row */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-6">
        {[
          { label: 'Total Grid Cells', value: GRID_CELLS.length.toLocaleString(), color: 'text-slate-100' },
          { label: 'Spatial Resolution', value: '0.25°', color: 'text-cyan-400' },
          { label: 'Coordinate System', value: 'EPSG:4326', color: 'text-indigo-400' },
          { label: 'Coverage Area', value: 'Tamil Nadu', color: 'text-emerald-400' },
        ].map((m, i) => (
          <div key={i} className="bg-[#111C2D] border border-slate-800 rounded-xl p-4 shadow-lg">
            <div className={`text-xl font-bold ${m.color}`}>{m.value}</div>
            <div className="text-xs text-slate-400 mt-0.5">{m.label}</div>
          </div>
        ))}
      </div>

      {/* Main content: map + sidebar */}
      <div className="flex flex-col lg:flex-row gap-6">

        {/* Map panel */}
        <div className="flex-1 bg-[#111C2D] rounded-xl border border-slate-800 p-4 shadow-xl">
          {/* Layer controls */}
          <div className="flex items-center justify-between mb-3 flex-wrap gap-2">
            <span className="text-xs font-bold text-slate-300 uppercase tracking-widest">Layer Controls</span>
            <div className="flex space-x-2">
              {(['status', 'rainfall', 'temperature'] as LayerKey[]).map(l => (
                <button
                  key={l}
                  onClick={() => setLayer(l)}
                  className={`px-3 py-1.5 rounded-lg text-xs font-semibold transition-all capitalize ${
                    layer === l ? 'bg-cyan-600 text-white shadow-lg' : 'bg-slate-800 text-slate-300 hover:bg-slate-700'
                  }`}
                >
                  {l === 'status' ? '🟢 Status' : l === 'rainfall' ? '🌧️ Rainfall' : '🌡️ Temperature'}
                </button>
              ))}
            </div>
            <div className="flex items-center space-x-2">
              <button onClick={() => setZoom(z => Math.min(z + 0.25, 2))}
                className="w-7 h-7 bg-slate-800 hover:bg-slate-700 rounded text-slate-300 text-sm font-bold">+</button>
              <span className="text-xs text-slate-400 w-10 text-center">{Math.round(zoom * 100)}%</span>
              <button onClick={() => setZoom(z => Math.max(z - 0.25, 0.5))}
                className="w-7 h-7 bg-slate-800 hover:bg-slate-700 rounded text-slate-300 text-sm font-bold">−</button>
            </div>
          </div>

          {/* SVG Grid Map */}
          <div className="overflow-auto rounded-lg bg-[#08111F] border border-slate-800" style={{ maxHeight: 620 }}>
            <svg
              width={SVG_W * zoom}
              height={SVG_H * zoom}
              viewBox={`0 0 ${SVG_W} ${SVG_H}`}
              style={{ display: 'block' }}
            >
              {/* Grid background */}
              <rect x={0} y={0} width={SVG_W} height={SVG_H} fill="#08111F" />

              {/* Grid cells */}
              {GRID_CELLS.map(cell => {
                const cx = lonToX(cell.longitude);
                const cy = latToY(cell.latitude);
                const fill = cellFill(cell, layer);
                return (
                  <rect
                    key={cell.grid_id}
                    x={cx - cellW / 2}
                    y={cy - cellH / 2}
                    width={cellW}
                    height={cellH}
                    fill={fill}
                    stroke="#1E2D40"
                    strokeWidth={0.4}
                    rx={1}
                    style={{ cursor: 'pointer', transition: 'opacity 0.15s' }}
                    onMouseEnter={() => handleMouseEnter(cell)}
                    onMouseLeave={handleMouseLeave}
                  />
                );
              })}

              {/* Axis labels */}
              {[8, 9, 10, 11, 12, 13].map(lat => (
                <text key={`lat-${lat}`} x={4} y={latToY(lat) + 3} fontSize={7} fill="#475569">{lat}°N</text>
              ))}
              {[76, 77, 78, 79, 80].map(lon => (
                <text key={`lon-${lon}`} x={lonToX(lon) - 8} y={SVG_H - 6} fontSize={7} fill="#475569">{lon}°E</text>
              ))}
            </svg>
          </div>

          {/* Legend */}
          <div className="mt-3 flex items-center flex-wrap gap-3 text-xs">
            <span className="text-slate-400 font-medium">Legend:</span>
            {layer === 'status' && <>
              <span className="flex items-center gap-1"><span className="w-3 h-3 rounded bg-emerald-500 inline-block" />Normal</span>
              <span className="flex items-center gap-1"><span className="w-3 h-3 rounded bg-orange-500 inline-block" />Warning</span>
              <span className="flex items-center gap-1"><span className="w-3 h-3 rounded bg-red-500 inline-block" />Critical</span>
            </>}
            {layer === 'rainfall' && <>
              <span className="flex items-center gap-1"><span className="w-3 h-3 rounded inline-block" style={{background:'rgba(0,80,55,0.8)'}} />Low (0 mm)</span>
              <span className="flex items-center gap-1"><span className="w-3 h-3 rounded inline-block" style={{background:'rgba(0,160,175,0.8)'}} />High (80 mm)</span>
            </>}
            {layer === 'temperature' && <>
              <span className="flex items-center gap-1"><span className="w-3 h-3 rounded inline-block" style={{background:'rgba(100,80,30,0.8)'}} />Cool (28°C)</span>
              <span className="flex items-center gap-1"><span className="w-3 h-3 rounded inline-block" style={{background:'rgba(255,40,30,0.8)'}} />Hot (42°C)</span>
            </>}
          </div>
        </div>

        {/* Hover inspect sidebar */}
        <div className="w-full lg:w-72 space-y-4">
          <div className="bg-[#111C2D] rounded-xl border border-slate-800 p-4 shadow-xl">
            <h3 className="text-sm font-bold text-slate-200 mb-3 flex items-center gap-2">
              <span className="w-2 h-2 rounded-full bg-cyan-400 animate-pulse" /> Grid Cell Inspector
            </h3>
            {hoveredCell ? (
              <div className="space-y-2.5 text-xs font-mono">
                <div className="bg-[#08111F] p-2.5 rounded-lg border border-slate-800">
                  <span className="text-slate-500 block">Grid ID</span>
                  <span className="text-cyan-400 font-bold">{hoveredCell.grid_id}</span>
                </div>
                <div className="grid grid-cols-2 gap-2">
                  <div className="bg-[#08111F] p-2 rounded-lg border border-slate-800">
                    <span className="text-slate-500 block">Lat</span>
                    <span className="text-slate-200">{hoveredCell.latitude}°N</span>
                  </div>
                  <div className="bg-[#08111F] p-2 rounded-lg border border-slate-800">
                    <span className="text-slate-500 block">Lon</span>
                    <span className="text-slate-200">{hoveredCell.longitude}°E</span>
                  </div>
                </div>
                <div className="bg-[#08111F] p-2.5 rounded-lg border border-slate-800">
                  <span className="text-slate-500 block">Rainfall</span>
                  <span className="text-blue-400 font-bold text-base">{hoveredCell.rainfall_mm} mm/day</span>
                </div>
                <div className="grid grid-cols-2 gap-2">
                  <div className="bg-[#08111F] p-2 rounded-lg border border-slate-800">
                    <span className="text-slate-500 block">Max Temp</span>
                    <span className="text-orange-400">{hoveredCell.max_temperature_c}°C</span>
                  </div>
                  <div className="bg-[#08111F] p-2 rounded-lg border border-slate-800">
                    <span className="text-slate-500 block">Min Temp</span>
                    <span className="text-sky-400">{hoveredCell.min_temperature_c}°C</span>
                  </div>
                </div>
                <div className="bg-[#08111F] p-2.5 rounded-lg border border-slate-800">
                  <span className="text-slate-500 block">Status</span>
                  <span className={`font-bold ${
                    hoveredCell.status === 'CRITICAL' ? 'text-red-400' :
                    hoveredCell.status === 'WARNING' ? 'text-orange-400' : 'text-emerald-400'
                  }`}>● {hoveredCell.status}</span>
                </div>
              </div>
            ) : (
              <div className="text-xs text-slate-500 italic py-4 text-center">
                Hover over a grid cell<br />to inspect climate values
              </div>
            )}
          </div>

          {/* Statistics card */}
          <div className="bg-[#111C2D] rounded-xl border border-slate-800 p-4 shadow-xl">
            <h3 className="text-sm font-bold text-slate-200 mb-3">Grid Statistics</h3>
            <div className="space-y-2 text-xs">
              {[
                { label: 'Critical Cells', value: GRID_CELLS.filter(c => c.status === 'CRITICAL').length, color: 'text-red-400' },
                { label: 'Warning Cells', value: GRID_CELLS.filter(c => c.status === 'WARNING').length, color: 'text-orange-400' },
                { label: 'Normal Cells', value: GRID_CELLS.filter(c => c.status === 'CURRENT').length, color: 'text-emerald-400' },
                { label: 'Avg Rainfall', value: `${(GRID_CELLS.reduce((s, c) => s + c.rainfall_mm, 0) / GRID_CELLS.length).toFixed(1)} mm`, color: 'text-blue-400' },
                { label: 'Avg Max Temp', value: `${(GRID_CELLS.reduce((s, c) => s + c.max_temperature_c, 0) / GRID_CELLS.length).toFixed(1)}°C`, color: 'text-orange-400' },
              ].map((s, i) => (
                <div key={i} className="flex justify-between items-center">
                  <span className="text-slate-400">{s.label}</span>
                  <span className={`font-bold font-mono ${s.color}`}>{s.value}</span>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default SpatialClimateGrid;
