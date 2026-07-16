import React from 'react';

interface FiltersProps {
  district: string;
  setDistrict: (val: string) => void;
  variable: 'temp' | 'rain' | 'risk';
  setVariable: (val: 'temp' | 'rain' | 'risk') => void;
  season: 'Monsoon' | 'Summer' | 'Winter' | 'Post-Monsoon';
  setSeason: (val: 'Monsoon' | 'Summer' | 'Winter' | 'Post-Monsoon') => void;
  startDate: string;
  setStartDate: (val: string) => void;
  endDate: string;
  setEndDate: (val: string) => void;
}

export const AnalysisFilters: React.FC<FiltersProps> = ({
  district, setDistrict,
  variable, setVariable,
  season, setSeason,
  startDate, setStartDate,
  endDate, setEndDate
}) => {
  const districts = ['Tamil Nadu', 'Chennai', 'Coimbatore', 'Madurai', 'Trichy', 'Salem', 'Kanyakumari', 'Vellore', 'Thanjavur'];
  const seasons = ['Monsoon', 'Summer', 'Winter', 'Post-Monsoon'];

  return (
    <div className="bg-[#111C2D] border border-slate-800 rounded-xl p-4 shadow-xl space-y-4 text-xs">
      <div>
        <h4 className="text-slate-200 font-bold uppercase tracking-wider mb-2">Analysis Filters</h4>
        <p className="text-slate-500 text-[10px]">Filter diagnostic diagnostic products</p>
      </div>

      <div className="space-y-3">
        {/* District */}
        <div>
          <label className="text-slate-400 block mb-1">District Focus</label>
          <select
            value={district}
            onChange={(e) => setDistrict(e.target.value)}
            className="w-full bg-[#08111F] text-slate-200 border border-slate-850 p-2 rounded-lg outline-none"
          >
            {districts.map(d => (
              <option key={d} value={d}>{d}</option>
            ))}
          </select>
        </div>

        {/* Variable */}
        <div>
          <label className="text-slate-400 block mb-1">Climate Variable</label>
          <div className="grid grid-cols-3 gap-1 bg-[#08111F] p-0.5 border border-slate-850 rounded-lg">
            {(['temp', 'rain', 'risk'] as const).map(v => (
              <button
                key={v}
                onClick={() => setVariable(v)}
                className={`py-1 rounded text-[10px] font-bold uppercase transition-all ${
                  variable === v ? 'bg-cyan-600 text-white shadow' : 'text-slate-450 hover:text-slate-200'
                }`}
              >
                {v === 'temp' ? 'Temp' : v === 'rain' ? 'Rain' : 'Risk'}
              </button>
            ))}
          </div>
        </div>

        {/* Season */}
        <div>
          <label className="text-slate-400 block mb-1">Season</label>
          <select
            value={season}
            onChange={(e: any) => setSeason(e.target.value)}
            className="w-full bg-[#08111F] text-slate-200 border border-slate-850 p-2 rounded-lg outline-none"
          >
            {seasons.map(s => (
              <option key={s} value={s}>{s} Season</option>
            ))}
          </select>
        </div>

        {/* Date Ranges */}
        <div className="grid grid-cols-2 gap-2">
          <div>
            <label className="text-slate-400 block mb-1">Start Date</label>
            <input
              type="date"
              value={startDate}
              onChange={(e) => setStartDate(e.target.value)}
              className="w-full bg-[#08111F] text-slate-200 border border-slate-850 p-2 rounded-lg outline-none text-[11px]"
            />
          </div>
          <div>
            <label className="text-slate-400 block mb-1">End Date</label>
            <input
              type="date"
              value={endDate}
              onChange={(e) => setEndDate(e.target.value)}
              className="w-full bg-[#08111F] text-slate-200 border border-slate-850 p-2 rounded-lg outline-none text-[11px]"
            />
          </div>
        </div>
      </div>
    </div>
  );
};
export default AnalysisFilters;
