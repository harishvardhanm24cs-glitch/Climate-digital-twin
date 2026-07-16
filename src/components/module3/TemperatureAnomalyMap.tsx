import React, { useState } from 'react';

interface DistrictGeoData {
  name: string;
  path: string; // SVG path
  cx: number;   // Centroid X
  cy: number;   // Centroid Y
}

const DISTRICT_SHAPES: DistrictGeoData[] = [
  { name: 'Chennai', path: 'M 350,110 L 370,110 L 370,130 L 350,130 Z', cx: 360, cy: 120 },
  { name: 'Vellore', path: 'M 250,90 L 340,110 L 330,140 L 240,120 Z', cx: 285, cy: 115 },
  { name: 'Salem', path: 'M 190,170 L 260,170 L 250,220 L 180,210 Z', cx: 220, cy: 190 },
  { name: 'Coimbatore', path: 'M 110,220 L 160,220 L 140,290 L 100,280 Z', cx: 128, cy: 250 },
  { name: 'Trichy', path: 'M 220,230 L 280,230 L 270,280 L 210,270 Z', cx: 245, cy: 255 },
  { name: 'Thanjavur', path: 'M 285,235 L 345,245 L 335,295 L 275,285 Z', cx: 310, cy: 265 },
  { name: 'Madurai', path: 'M 170,295 L 230,295 L 220,345 L 160,335 Z', cx: 195, cy: 315 },
  { name: 'Kanyakumari', path: 'M 140,380 L 180,380 L 170,420 L 130,410 Z', cx: 155, cy: 400 }
];

interface TempMapProps {
  districtValues: Record<string, { tempAnomaly: number }>;
}

export const TemperatureAnomalyMap: React.FC<TempMapProps> = ({ districtValues }) => {
  const [hovered, setHovered] = useState<string | null>(null);

  const getFillColor = (name: string) => {
    const vals = districtValues[name] || { tempAnomaly: 0.0 };
    const t = vals.tempAnomaly;
    if (t > 2.5) return 'rgba(239, 68, 68, 0.75)';  // Extreme Warm (red)
    if (t > 0.8) return 'rgba(245, 158, 11, 0.7)';   // Above Normal (orange)
    if (t > -0.8) return 'rgba(16, 185, 129, 0.6)';  // Normal (green)
    return 'rgba(59, 130, 246, 0.75)';               // Below Normal (blue)
  };

  return (
    <div className="bg-[#111C2D] border border-slate-800 rounded-xl p-5 shadow-xl flex flex-col md:flex-row gap-5">
      
      {/* Map view */}
      <div className="flex-1 bg-[#08111F] rounded-lg border border-slate-850 p-3 flex justify-center items-center relative overflow-hidden h-[340px]">
        <svg className="w-full h-full max-w-[360px] max-h-[340px]" viewBox="50 60 350 380">
          <g>
            {DISTRICT_SHAPES.map((d) => (
              <path
                key={d.name}
                d={d.path}
                fill={getFillColor(d.name)}
                stroke="#1E293B"
                strokeWidth={hovered === d.name ? 2 : 1}
                className="transition-all cursor-pointer hover:stroke-cyan-400 hover:opacity-90"
                onMouseEnter={() => setHovered(d.name)}
                onMouseLeave={() => setHovered(null)}
              />
            ))}

            {/* Labels */}
            {DISTRICT_SHAPES.map((d) => (
              <text
                key={`label-${d.name}`}
                x={d.cx}
                y={d.cy}
                fill="#FFF"
                fontSize={8}
                fontFamily="monospace"
                textAnchor="middle"
                className="pointer-events-none select-none drop-shadow font-semibold"
              >
                {d.name.substring(0, 4)}
              </text>
            ))}
          </g>
        </svg>

        {/* Floating tooltip */}
        {hovered && (
          <div className="absolute bottom-4 left-4 bg-slate-950/95 border border-cyan-500/30 p-2.5 rounded-lg text-[10px] font-mono text-slate-300 w-44 shadow-lg">
            <div className="font-bold text-cyan-400 border-b border-slate-850 pb-1 mb-1.5 uppercase">{hovered}</div>
            <div className="flex justify-between">
              <span>Temp Anomaly:</span>
              <span className="text-rose-450 font-bold">
                {districtValues[hovered]?.tempAnomaly >= 0 ? '+' : ''}{districtValues[hovered]?.tempAnomaly || 0.0} °C
              </span>
            </div>
          </div>
        )}
      </div>

      {/* Legend & Sidebar info */}
      <div className="w-full md:w-52 flex flex-col justify-between text-xs space-y-4">
        <div>
          <h4 className="text-slate-200 font-bold uppercase tracking-wider mb-2">Temperature Anomaly Map</h4>
          <p className="text-slate-500 text-[10px] leading-relaxed">
            GIS visualizer rendering deviations from historical baseline temperature ranges.
          </p>
        </div>

        {/* Legend */}
        <div className="bg-[#08111F] p-3 rounded-lg border border-slate-850 space-y-2">
          <div className="font-bold text-[9px] uppercase tracking-wider text-slate-400 mb-1">Severity scale</div>
          <div className="flex items-center gap-2">
            <span className="w-3 h-3 rounded bg-red-500/80" />
            <span className="text-slate-350 text-[10px]">Extreme Heat (&gt;2.5°C)</span>
          </div>
          <div className="flex items-center gap-2">
            <span className="w-3 h-3 rounded bg-amber-500/70" />
            <span className="text-slate-350 text-[10px]">Above Normal (0.8°C to 2.5°C)</span>
          </div>
          <div className="flex items-center gap-2">
            <span className="w-3 h-3 rounded bg-emerald-500/60" />
            <span className="text-slate-350 text-[10px]">Normal (-0.8°C to 0.8°C)</span>
          </div>
          <div className="flex items-center gap-2">
            <span className="w-3 h-3 rounded bg-blue-500/80" />
            <span className="text-slate-350 text-[10px]">Cool Deviation (&lt;-0.8°C)</span>
          </div>
        </div>
      </div>

    </div>
  );
};
export default TemperatureAnomalyMap;
