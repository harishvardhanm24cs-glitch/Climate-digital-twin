import React, { useState } from 'react';

const FEATURES = ['rainfall', 'max_temp', 'min_temp', 'rolling_rain', 'drought_index', 'heatwave_index'];

// Simulated correlation matrix values
const CORRELATION_MATRIX: Record<string, Record<string, number>> = {
  rainfall: { rainfall: 1.0, max_temp: -0.32, min_temp: 0.15, rolling_rain: 0.88, drought_index: -0.82, heatwave_index: -0.28 },
  max_temp: { rainfall: -0.32, max_temp: 1.0, min_temp: 0.65, rolling_rain: -0.25, drought_index: 0.45, heatwave_index: 0.92 },
  min_temp: { rainfall: 0.15, max_temp: 0.65, min_temp: 1.0, rolling_rain: 0.08, drought_index: -0.12, heatwave_index: 0.42 },
  rolling_rain: { rainfall: 0.88, max_temp: -0.25, min_temp: 0.08, rolling_rain: 1.0, drought_index: -0.85, heatwave_index: -0.22 },
  drought_index: { rainfall: -0.82, max_temp: 0.45, min_temp: -0.12, rolling_rain: -0.85, drought_index: 1.0, heatwave_index: 0.38 },
  heatwave_index: { rainfall: -0.28, max_temp: 0.92, min_temp: 0.42, rolling_rain: -0.22, drought_index: 0.38, heatwave_index: 1.0 }
};

export const FeatureCorrelation: React.FC = () => {
  const [hoveredCell, setHoveredCell] = useState<{ x: string; y: string; val: number } | null>(null);

  const getHeatmapColor = (val: number) => {
    // scale from -1.0 to 1.0
    // positive: red gradient
    // negative: blue gradient
    if (val === 1.0) return 'rgba(99, 102, 241, 0.9)'; // Diagonal z-axis identity (indigo)
    
    if (val >= 0) {
      const alpha = Math.min(1.0, val * 1.1);
      return `rgba(239, 68, 68, ${alpha})`; // red
    } else {
      const alpha = Math.min(1.0, Math.abs(val) * 1.1);
      return `rgba(59, 130, 246, ${alpha})`; // blue
    }
  };

  return (
    <div className="bg-[#111C2D] border border-slate-800 rounded-xl p-5 shadow-xl space-y-4">
      <div>
        <h3 className="text-sm font-bold text-slate-200 uppercase tracking-wider">Feature Correlation Heatmap</h3>
        <p className="text-[10px] text-slate-500">Pearsons correlation matrix computed across engineered tensors</p>
      </div>

      <div className="flex flex-col sm:flex-row gap-5 items-center justify-center relative">
        {/* Heatmap Grid */}
        <div className="grid grid-cols-6 gap-1 w-full max-w-[280px]">
          {FEATURES.map((row) => (
            <React.Fragment key={row}>
              {FEATURES.map((col) => {
                const val = CORRELATION_MATRIX[row][col];
                return (
                  <div
                    key={`${row}-${col}`}
                    style={{ backgroundColor: getHeatmapColor(val) }}
                    className="w-10 h-10 rounded border border-slate-900/60 cursor-pointer flex items-center justify-center text-[8px] font-mono font-bold text-white shadow-sm hover:ring-2 hover:ring-cyan-400 transition-all select-none"
                    onMouseEnter={() => setHoveredCell({ x: row, y: col, val })}
                    onMouseLeave={() => setHoveredCell(null)}
                  >
                    {val === 1.0 ? '1.0' : val.toFixed(2)}
                  </div>
                );
              })}
            </React.Fragment>
          ))}
        </div>

        {/* Info Box */}
        <div className="w-full sm:w-44 bg-[#08111F] rounded-lg border border-slate-850 p-3 flex flex-col justify-center h-28 text-xs font-mono">
          {hoveredCell ? (
            <div className="space-y-1.5">
              <div className="text-[9px] text-slate-500 uppercase">Correlation Pair</div>
              <div className="font-bold text-slate-200 text-[10px] break-all">{hoveredCell.x}</div>
              <div className="text-indigo-400 text-[9px] font-semibold">x</div>
              <div className="font-bold text-slate-200 text-[10px] break-all">{hoveredCell.y}</div>
              <div className="text-sm font-bold text-cyan-400 border-t border-slate-850 pt-1 mt-1">
                r = {hoveredCell.val}
              </div>
            </div>
          ) : (
            <div className="text-slate-500 text-center text-[10px] leading-relaxed">
              Hover over a cell grid to inspect Pearson coefficients.
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
export default FeatureCorrelation;
