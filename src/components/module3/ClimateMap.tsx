import React, { useState } from 'react';

interface DistrictGeoData {
  name: string;
  path: string; // SVG path
  cx: number;   // Centroid X
  cy: number;   // Centroid Y
  region: 'Coastal' | 'Inland' | 'Hilly' | 'Southern';
}

const DISTRICT_SHAPES: DistrictGeoData[] = [
  { name: 'Chennai', region: 'Coastal', path: 'M 350,110 L 370,110 L 370,130 L 350,130 Z', cx: 360, cy: 120 },
  { name: 'Vellore', region: 'Inland', path: 'M 250,90 L 340,110 L 330,140 L 240,120 Z', cx: 285, cy: 115 },
  { name: 'Salem', region: 'Inland', path: 'M 190,170 L 260,170 L 250,220 L 180,210 Z', cx: 220, cy: 190 },
  { name: 'Coimbatore', region: 'Hilly', path: 'M 110,220 L 160,220 L 140,290 L 100,280 Z', cx: 128, cy: 250 },
  { name: 'Trichy', region: 'Inland', path: 'M 220,230 L 280,230 L 270,280 L 210,270 Z', cx: 245, cy: 255 },
  { name: 'Thanjavur', region: 'Coastal', path: 'M 285,235 L 345,245 L 335,295 L 275,285 Z', cx: 310, cy: 265 },
  { name: 'Madurai', region: 'Southern', path: 'M 170,295 L 230,295 L 220,345 L 160,335 Z', cx: 195, cy: 315 },
  { name: 'Kanyakumari', region: 'Southern', path: 'M 140,380 L 180,380 L 170,420 L 130,410 Z', cx: 155, cy: 400 }
];

interface ClimateMapProps {
  variable: 'temp' | 'rain' | 'risk';
  districtValues: Record<string, { temp: number; rain: number; risk: number }>;
}

export const ClimateMap: React.FC<ClimateMapProps> = ({ variable, districtValues }) => {
  const [hovered, setHovered] = useState<string | null>(null);

  const getFillColor = (name: string) => {
    const vals = districtValues[name] || { temp: 32.0, rain: 10.0, risk: 1.0 };
    if (variable === 'temp') {
      const t = vals.temp;
      if (t > 37.0) return 'rgba(239, 68, 68, 0.75)'; // red
      if (t > 34.0) return 'rgba(245, 158, 11, 0.7)';  // orange
      return 'rgba(234, 179, 8, 0.6)';                // yellow
    } else if (variable === 'rain') {
      const r = vals.rain;
      if (r > 30.0) return 'rgba(59, 130, 246, 0.75)'; // dark blue
      if (r > 10.0) return 'rgba(0, 229, 255, 0.65)';  // light cyan
      return 'rgba(30, 41, 59, 0.7)';                  // dry slate
    } else {
      const rk = vals.risk;
      if (rk > 2.5) return 'rgba(239, 68, 68, 0.75)';
      if (rk > 1.5) return 'rgba(245, 158, 11, 0.7)';
      return 'rgba(16, 185, 129, 0.65)';
    }
  };

  const getLegendInfo = () => {
    if (variable === 'temp') {
      return [
        { color: 'bg-red-500/80', label: 'Extreme Heat (>37°C)' },
        { color: 'bg-amber-500/70', label: 'Warm (34°C - 37°C)' },
        { color: 'bg-yellow-500/60', label: 'Mild (<34°C)' }
      ];
    } else if (variable === 'rain') {
      return [
        { color: 'bg-blue-500/80', label: 'Heavy (>30 mm)' },
        { color: 'bg-cyan-500/60', label: 'Moderate (10 - 30 mm)' },
        { color: 'bg-slate-700/60', label: 'Light/Dry (<10 mm)' }
      ];
    } else {
      return [
        { color: 'bg-red-500/80', label: 'Critical Risk (>2.5)' },
        { color: 'bg-amber-500/70', label: 'Warning Risk (1.5 - 2.5)' },
        { color: 'bg-emerald-500/60', label: 'Normal Risk (<1.5)' }
      ];
    }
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
          <div className="absolute bottom-4 left-4 bg-slate-950/95 border border-cyan-500/30 p-2.5 rounded-lg text-[10px] font-mono text-slate-300 w-36 shadow-lg">
            <div className="font-bold text-cyan-400 border-b border-slate-850 pb-1 mb-1.5 uppercase">{hovered}</div>
            <div className="flex justify-between">
              <span>Temp:</span>
              <span className="text-rose-400 font-bold">{districtValues[hovered]?.temp || 32.5}°C</span>
            </div>
            <div className="flex justify-between">
              <span>Rain:</span>
              <span className="text-cyan-400 font-bold">{districtValues[hovered]?.rain || 5.0}mm</span>
            </div>
            <div className="flex justify-between">
              <span>Risk:</span>
              <span className="text-amber-400 font-bold">{districtValues[hovered]?.risk || 1.1}</span>
            </div>
            <div className="text-[8px] text-slate-500 mt-1 uppercase">Region: {DISTRICT_SHAPES.find(d => d.name === hovered)?.region}</div>
          </div>
        )}
      </div>

      {/* Legend & Sidebar info */}
      <div className="w-full md:w-52 flex flex-col justify-between text-xs space-y-4">
        <div>
          <h4 className="text-slate-200 font-bold uppercase tracking-wider mb-2">Tamil Nadu GIS Layers</h4>
          <p className="text-slate-500 text-[10px] leading-relaxed">
            Visualization of {variable === 'temp' ? 'Temperature Distribution' : variable === 'rain' ? 'Rainfall Distribution' : 'Risk Index Score'} across mapped districts.
          </p>
        </div>

        {/* Legend */}
        <div className="bg-[#08111F] p-3 rounded-lg border border-slate-850 space-y-2">
          <div className="font-bold text-[9px] uppercase tracking-wider text-slate-400 mb-1">Layer Legend</div>
          {getLegendInfo().map((leg, i) => (
            <div key={i} className="flex items-center gap-2">
              <span className={`w-3 h-3 rounded ${leg.color}`} />
              <span className="text-slate-300 text-[10px]">{leg.label}</span>
            </div>
          ))}
        </div>
      </div>

    </div>
  );
};
export default ClimateMap;
