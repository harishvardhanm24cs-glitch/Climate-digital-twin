import React from 'react';

const TAMIL_NADU_DISTRICTS = [
  "Chennai", "Coimbatore", "Madurai", "Trichy", "Salem",
  "Vellore", "Thanjavur", "Kanyakumari", "Dindigul", "Erode",
  "Tirunelveli", "Tiruppur", "Thoothukudi", "Namakkal", "Karur"
];

interface SpatialCoverageProps {
  score: number;
  coveredDistricts: string[];
  missingDistricts: string[];
  totalExpected: number;
  totalCovered: number;
  status: string;
}

export const SpatialCoverage: React.FC<SpatialCoverageProps> = ({
  score, coveredDistricts, missingDistricts, totalExpected, totalCovered, status
}) => {
  return (
    <div className="bg-[#111C2D] border border-slate-800 rounded-xl p-5 shadow-xl space-y-4">
      <div className="flex items-center justify-between">
        <div>
          <p className="text-[10px] text-slate-500 font-bold uppercase tracking-widest">Spatial Coverage</p>
          <h3 className="text-sm font-bold text-slate-200">Tamil Nadu District Coverage</h3>
        </div>
        <div className={`text-right`}>
          <div className={`text-2xl font-black font-mono ${score >= 80 ? 'text-emerald-400' : 'text-amber-400'}`}>
            {score}%
          </div>
          <div className="text-[9px] text-slate-500">{totalCovered}/{totalExpected} districts</div>
        </div>
      </div>

      {/* Progress bar */}
      <div className="w-full bg-slate-800 rounded-full h-2">
        <div
          className={`h-2 rounded-full transition-all duration-700 ${score >= 80 ? 'bg-emerald-500' : 'bg-amber-500'}`}
          style={{ width: `${score}%` }}
        />
      </div>

      {/* District grid */}
      <div className="grid grid-cols-3 gap-1.5">
        {TAMIL_NADU_DISTRICTS.map(d => {
          const covered = coveredDistricts.includes(d);
          return (
            <div
              key={d}
              title={d}
              aria-label={`${d}: ${covered ? 'covered' : 'missing'}`}
              className={`text-[9px] font-bold px-2 py-1 rounded border text-center truncate cursor-default ${
                covered
                  ? 'bg-emerald-500/10 border-emerald-500/30 text-emerald-400'
                  : 'bg-red-500/10 border-red-500/30 text-red-400'
              }`}
            >
              {covered ? '✓' : '✕'} {d}
            </div>
          );
        })}
      </div>

      {missingDistricts.length > 0 && (
        <div className="text-[10px] text-red-400 bg-red-500/5 border border-red-500/20 rounded-lg p-2">
          ⚠ Missing districts: {missingDistricts.join(', ')}
        </div>
      )}
    </div>
  );
};
export default SpatialCoverage;
