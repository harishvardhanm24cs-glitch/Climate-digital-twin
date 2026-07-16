import React from 'react';

export const ErrorInspector: React.FC = () => {
  return (
    <div className="bg-[#111C2D] rounded-xl border border-slate-800 p-5 shadow-xl">
      <h3 className="text-md font-bold text-slate-100 mb-3">QA Error & Warning Inspector Panel</h3>
      <div className="bg-[#08111F] p-3 rounded-lg border border-slate-800 text-xs font-mono space-y-2 text-slate-300">
        <div className="text-amber-400">⚠ [WARNING] [IMD_RAIN] 2 Outliers detected exceeding 850mm/day threshold (Verified physical monsoon event).</div>
        <div className="text-emerald-400">✓ [PASS] [IMD_MAXT] Physical temperature bounds verified (-20°C to 60°C). Zero Min &gt; Max violations.</div>
        <div className="text-emerald-400">✓ [PASS] [IMD_MINT] SHA256 cryptographic checksum matched archive repository index.</div>
      </div>
    </div>
  );
};

export const RecommendationPanel: React.FC = () => {
  return (
    <div className="bg-[#111C2D] rounded-xl border border-slate-800 p-5 shadow-xl">
      <h3 className="text-md font-bold text-slate-100 mb-3">Validation Recommendations</h3>
      <ul className="text-xs space-y-2 text-slate-300">
        <li className="flex items-center space-x-2">
          <span className="text-emerald-400 font-bold">✓</span>
          <span>Datasets approved for Phase 1.4 Dataset Harmonization.</span>
        </li>
        <li className="flex items-center space-x-2">
          <span className="text-cyan-400 font-bold">ℹ</span>
          <span>Preserve raw physical outlier records without truncation.</span>
        </li>
      </ul>
    </div>
  );
};
