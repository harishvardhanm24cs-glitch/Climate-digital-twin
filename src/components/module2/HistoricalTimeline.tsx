import React, { useState, useEffect, useMemo, useRef } from 'react';
import { AreaChart, Area, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid, ReferenceLine } from 'recharts';

// ─────────────────────────────────────────────────
// Seed Data Generation (30 days of June 2026)
// ─────────────────────────────────────────────────
interface GridState {
  grid_id: string;
  rainfall: number;
  max_temp: number;
  min_temp: number;
  risk_score: number;
  status: 'CURRENT' | 'WARNING' | 'CRITICAL';
}

interface TimelineDatePoint {
  date: string;
  year: number;
  month: number;
  day: number;
  avg_max_temp: number;
  total_rainfall: number;
  avg_risk_score: number;
  grids: Record<string, GridState>;
}

const GRID_IDS = ['TN_0800_7600', 'TN_0825_7625', 'TN_1100_7800', 'TN_1325_8025', 'TN_1350_8050'];

function generateMockTimeline(): TimelineDatePoint[] {
  const points: TimelineDatePoint[] = [];
  const start = new Date('2026-06-01');

  for (let i = 0; i < 30; i++) {
    const d = new Date(start);
    d.setDate(start.getDate() + i);

    const dateStr = d.toISOString().split('T')[0];
    const baseTemp = 32.2 + Math.sin(i / 4.0) * 2.0 + (i % 6 === 0 ? 1.0 : 0);
    const baseRain = Math.max(0, Math.sin(i / 2.5) * 12 + (i % 8 === 0 ? 30 : 0) - 3);
    const baseRisk = 1.2 + (baseTemp > 33.5 ? 0.6 : 0) + (baseRain > 15.0 ? 0.5 : 0) + (i % 12 === 0 ? 0.4 : 0);

    const gridMap: Record<string, GridState> = {};
    let tempSum = 0;
    let rainSum = 0;
    let riskSum = 0;

    GRID_IDS.forEach((gridId, idx) => {
      const offsetSeed = (idx * 13) % 5;
      const gTemp = parseFloat((baseTemp + offsetSeed * 0.3 - 0.8).toFixed(1));
      const gRain = parseFloat(Math.max(0, baseRain + (offsetSeed - 2) * 5).toFixed(1));
      const gRisk = parseFloat(Math.max(0.4, baseRisk + (offsetSeed * 0.08) - 0.15).toFixed(2));

      tempSum += gTemp;
      rainSum += gRain;
      riskSum += gRisk;

      gridMap[gridId] = {
        grid_id: gridId,
        rainfall: gRain,
        max_temp: gTemp,
        min_temp: parseFloat((gTemp - 7.5 - (idx % 2)).toFixed(1)),
        risk_score: gRisk,
        status: gRisk > 2.4 ? 'CRITICAL' : gRisk > 1.7 ? 'WARNING' : 'CURRENT',
      };
    });

    points.push({
      date: dateStr,
      year: d.getFullYear(),
      month: d.getMonth() + 1,
      day: d.getDate(),
      avg_max_temp: parseFloat((tempSum / GRID_IDS.length).toFixed(2)),
      total_rainfall: parseFloat(rainSum.toFixed(1)),
      avg_risk_score: parseFloat((riskSum / GRID_IDS.length).toFixed(2)),
      grids: gridMap,
    });
  }

  return points;
}

const TIMELINE_DATA = generateMockTimeline();

export const HistoricalTimeline: React.FC = () => {
  // Navigation & Playback State
  const [currentIndex, setCurrentIndex] = useState(15);
  const [isPlaying, setIsPlaying] = useState(false);
  const [playSpeed, setPlaySpeed] = useState(1000); // ms per step
  const [loopPlayback, setLoopPlayback] = useState(true);
  const [activeParam, setActiveParam] = useState<'temp' | 'rain' | 'risk'>('temp');
  const [resolution, setResolution] = useState<'daily' | 'weekly' | 'monthly'>('daily');

  // Comparison State
  const [compareMode, setCompareMode] = useState(false);
  const [compareDateA, setCompareDateA] = useState(TIMELINE_DATA[5].date);
  const [compareDateB, setCompareDateB] = useState(TIMELINE_DATA[25].date);

  // Playback timer ref
  const timerRef = useRef<NodeJS.Timeout | null>(null);

  // Current active date data
  const currentPoint = TIMELINE_DATA[currentIndex];

  // Playback loop
  useEffect(() => {
    if (isPlaying) {
      timerRef.current = setInterval(() => {
        setCurrentIndex((prev) => {
          if (prev >= TIMELINE_DATA.length - 1) {
            if (loopPlayback) {
              return 0; // Loop back to start
            } else {
              setIsPlaying(false);
              return prev;
            }
          }
          return prev + 1;
        });
      }, playSpeed);
    } else {
      if (timerRef.current) {
        clearInterval(timerRef.current);
      }
    }
    return () => {
      if (timerRef.current) clearInterval(timerRef.current);
    };
  }, [isPlaying, playSpeed, loopPlayback]);

  // Replay shortcuts
  const replayYesterday = () => {
    setIsPlaying(false);
    // Yesterday is index 28 (relative to index 29 as today)
    setCurrentIndex(Math.max(0, TIMELINE_DATA.length - 2));
    setTimeout(() => setIsPlaying(true), 100);
  };

  const replayLastWeek = () => {
    setIsPlaying(false);
    // Last week is index 22
    setCurrentIndex(Math.max(0, TIMELINE_DATA.length - 8));
    setTimeout(() => setIsPlaying(true), 100);
  };

  const replayLastMonth = () => {
    setIsPlaying(false);
    // Last month is index 0
    setCurrentIndex(0);
    setTimeout(() => setIsPlaying(true), 100);
  };

  // Calendar date picker input handler
  const handleCalendarChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const targetDate = e.target.value;
    const index = TIMELINE_DATA.findIndex((p) => p.date === targetDate);
    if (index !== -1) {
      setCurrentIndex(index);
    }
  };

  // Aggregated data computation
  const chartData = useMemo(() => {
    if (resolution === 'daily') {
      return TIMELINE_DATA.map((p) => ({
        date: p.date,
        temp: p.avg_max_temp,
        rain: p.total_rainfall,
        risk: p.avg_risk_score,
      }));
    } else if (resolution === 'weekly') {
      const weekly = [];
      for (let i = 0; i < TIMELINE_DATA.length; i += 7) {
        const slice = TIMELINE_DATA.slice(i, i + 7);
        const avgTemp = slice.reduce((s, p) => s + p.avg_max_temp, 0) / slice.length;
        const totalRain = slice.reduce((s, p) => s + p.total_rainfall, 0);
        const avgRisk = slice.reduce((s, p) => s + p.avg_risk_score, 0) / slice.length;
        weekly.push({
          date: `Week ${Math.floor(i / 7) + 1}`,
          temp: parseFloat(avgTemp.toFixed(2)),
          rain: parseFloat(totalRain.toFixed(1)),
          risk: parseFloat(avgRisk.toFixed(2)),
        });
      }
      return weekly;
    } else {
      const avgTemp = TIMELINE_DATA.reduce((s, p) => s + p.avg_max_temp, 0) / TIMELINE_DATA.length;
      const totalRain = TIMELINE_DATA.reduce((s, p) => s + p.total_rainfall, 0);
      const avgRisk = TIMELINE_DATA.reduce((s, p) => s + p.avg_risk_score, 0) / TIMELINE_DATA.length;
      return [
        {
          date: 'June 2026',
          temp: parseFloat(avgTemp.toFixed(2)),
          rain: parseFloat(totalRain.toFixed(1)),
          risk: parseFloat(avgRisk.toFixed(2)),
        },
      ];
    }
  }, [resolution]);

  // Parameter metadata
  const paramMeta = {
    temp: { label: 'Avg Max Temperature', unit: '°C', color: '#ff3366', fill: 'url(#tempGlow2)' },
    rain: { label: 'Total Rainfall', unit: 'mm', color: '#00e5ff', fill: 'url(#rainGlow2)' },
    risk: { label: 'Average Risk Score', unit: '', color: '#ffaa00', fill: 'url(#riskGlow2)' },
  }[activeParam];

  // Calculate drift for comparison mode
  const driftReport = useMemo(() => {
    const ptA = TIMELINE_DATA.find((p) => p.date === compareDateA);
    const ptB = TIMELINE_DATA.find((p) => p.date === compareDateB);
    if (!ptA || !ptB) return null;

    const tempDrift = ptB.avg_max_temp - ptA.avg_max_temp;
    const rainDrift = ptB.total_rainfall - ptA.total_rainfall;
    const riskDrift = ptB.avg_risk_score - ptA.avg_risk_score;

    const gridDrifts = GRID_IDS.map((gridId) => {
      const gA = ptA.grids[gridId];
      const gB = ptB.grids[gridId];
      return {
        grid_id: gridId,
        temp_change: parseFloat((gB.max_temp - gA.max_temp).toFixed(1)),
        rain_change: parseFloat((gB.rainfall - gA.rainfall).toFixed(1)),
        risk_change: parseFloat((gB.risk_score - gA.risk_score).toFixed(2)),
      };
    });

    return {
      tempDrift: parseFloat(tempDrift.toFixed(2)),
      rainDrift: parseFloat(rainDrift.toFixed(1)),
      riskDrift: parseFloat(riskDrift.toFixed(2)),
      grids: gridDrifts,
    };
  }, [compareDateA, compareDateB]);

  return (
    <div className="space-y-6">

      {/* ── Playback Shortcut Action Panel ── */}
      <div className="bg-[#111C2D] border border-slate-800 rounded-xl p-4 shadow-lg flex flex-col md:flex-row items-center justify-between gap-4">
        <div>
          <h3 className="text-sm font-bold text-slate-200">Replay Observation Ranges</h3>
          <p className="text-xs text-slate-500 mt-0.5">Quickly skip and trigger playback for typical historical timelines</p>
        </div>
        <div className="flex flex-wrap gap-2.5">
          <button
            onClick={replayYesterday}
            className="px-4 py-2 rounded-lg bg-[#08111F] hover:bg-[#16253A] border border-slate-800 hover:border-cyan-700/50 text-cyan-400 text-xs font-bold transition-all shadow"
          >
            ⏮ Replay Yesterday
          </button>
          <button
            onClick={replayLastWeek}
            className="px-4 py-2 rounded-lg bg-[#08111F] hover:bg-[#16253A] border border-slate-800 hover:border-cyan-700/50 text-cyan-400 text-xs font-bold transition-all shadow"
          >
            ⏪ Replay Last Week
          </button>
          <button
            onClick={replayLastMonth}
            className="px-4 py-2 rounded-lg bg-[#08111F] hover:bg-[#16253A] border border-slate-800 hover:border-cyan-700/50 text-cyan-400 text-xs font-bold transition-all shadow"
          >
            ⏮ Replay Last Month
          </button>
        </div>
      </div>

      {/* ── Metric Cards Row ── */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <div className="bg-[#111C2D] border border-slate-800 rounded-xl p-4 shadow-lg">
          <div className="text-slate-400 text-[11px] font-semibold uppercase tracking-wider mb-1">Observation Date</div>
          <div className="text-2xl font-extrabold text-white">{currentPoint.date}</div>
          <div className="text-xs text-cyan-400 font-semibold mt-1">Timeline Index: {currentIndex + 1} / 30</div>
        </div>

        <div className="bg-[#111C2D] border border-slate-800 rounded-xl p-4 shadow-lg">
          <div className="text-slate-400 text-[11px] font-semibold uppercase tracking-wider mb-1">Avg Max Temp</div>
          <div className="text-2xl font-extrabold text-pink-500">{currentPoint.avg_max_temp}°C</div>
          <div className="text-xs text-slate-500 mt-1">Grid Range: 31.0°C - 35.5°C</div>
        </div>

        <div className="bg-[#111C2D] border border-slate-800 rounded-xl p-4 shadow-lg">
          <div className="text-slate-400 text-[11px] font-semibold uppercase tracking-wider mb-1">Total Rainfall</div>
          <div className="text-2xl font-extrabold text-cyan-400">{currentPoint.total_rainfall} mm</div>
          <div className="text-xs text-slate-500 mt-1">5 spatial stations aggregated</div>
        </div>

        <div className="bg-[#111C2D] border border-slate-800 rounded-xl p-4 shadow-lg">
          <div className="text-slate-400 text-[11px] font-semibold uppercase tracking-wider mb-1">Grid Risk Score</div>
          <div className="text-2xl font-extrabold text-amber-500">{currentPoint.avg_risk_score}</div>
          <div className="text-xs text-slate-500 mt-1">Based on thermal thresholds</div>
        </div>
      </div>

      {/* ── Main Layout: Scrubber, Charts, Controls ── */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">

        {/* Replay Console & Chart */}
        <div className="lg:col-span-2 bg-[#111C2D] border border-slate-800 rounded-xl p-5 shadow-xl space-y-4">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between border-b border-slate-800/60 pb-3 gap-2">
            <div>
              <h3 className="text-sm font-bold text-slate-200">Playback Console & Parameters</h3>
              <p className="text-xs text-slate-500 mt-0.5">Control replay speeds and parameter charting</p>
            </div>
            
            <div className="flex gap-2 items-center">
              <select
                value={resolution}
                onChange={(e: any) => setResolution(e.target.value)}
                className="bg-[#08111F] text-xs font-bold text-slate-300 border border-slate-800 px-2 py-1 rounded"
              >
                <option value="daily">Daily Resolution</option>
                <option value="weekly">Weekly Resolution</option>
                <option value="monthly">Monthly Aggregation</option>
              </select>

              <div className="flex bg-[#08111F] border border-slate-800 p-0.5 rounded gap-1">
                {(['temp', 'rain', 'risk'] as const).map((p) => (
                  <button
                    key={p}
                    onClick={() => setActiveParam(p)}
                    className={`px-2 py-0.5 rounded text-[10px] font-bold uppercase transition-all ${
                      activeParam === p ? 'bg-cyan-600 text-white shadow' : 'text-slate-400 hover:text-slate-200'
                    }`}
                  >
                    {p}
                  </button>
                ))}
              </div>
            </div>
          </div>

          {/* Interactive Recharts Chart */}
          <div className="h-64 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={chartData} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
                <defs>
                  <linearGradient id="tempGlow2" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#ff3366" stopOpacity={0.25} />
                    <stop offset="95%" stopColor="#ff3366" stopOpacity={0} />
                  </linearGradient>
                  <linearGradient id="rainGlow2" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#00e5ff" stopOpacity={0.25} />
                    <stop offset="95%" stopColor="#00e5ff" stopOpacity={0} />
                  </linearGradient>
                  <linearGradient id="riskGlow2" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#ffaa00" stopOpacity={0.25} />
                    <stop offset="95%" stopColor="#ffaa00" stopOpacity={0} />
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" stroke="#16253A/40" />
                <XAxis dataKey="date" stroke="#64748B" fontSize={10} tickLine={false} />
                <YAxis stroke="#64748B" fontSize={10} tickLine={false} />
                <Tooltip
                  contentStyle={{
                    background: '#08111F',
                    border: '1px solid #1e293b',
                    borderRadius: '8px',
                    fontSize: '11px',
                    color: '#e2e8f0',
                  }}
                />
                <Area
                  type="monotone"
                  dataKey={activeParam}
                  stroke={paramMeta.color}
                  strokeWidth={2.5}
                  fill={paramMeta.fill}
                />
                {resolution === 'daily' && (
                  <ReferenceLine
                    x={currentPoint.date}
                    stroke="rgba(0, 229, 255, 0.6)"
                    strokeDasharray="3 3"
                    label={{ value: 'Focus', position: 'top', fill: '#00e5ff', fontSize: 10 }}
                  />
                )}
              </AreaChart>
            </ResponsiveContainer>
          </div>

          {/* Timeline controls */}
          <div className="bg-[#08111F] p-4 rounded-xl border border-slate-800 space-y-4">
            
            {/* Scrubber and Direct Calendar Selector Row */}
            <div className="flex flex-col sm:flex-row items-center gap-4 justify-between">
              <div className="flex-1 w-full flex items-center gap-3">
                <span className="text-[10px] font-mono text-slate-500">2026-06-01</span>
                <input
                  type="range"
                  min={0}
                  max={TIMELINE_DATA.length - 1}
                  value={currentIndex}
                  onChange={(e) => setCurrentIndex(parseInt(e.target.value))}
                  className="flex-1 accent-cyan-500 h-1.5 bg-slate-800 rounded-lg appearance-none cursor-pointer"
                />
                <span className="text-[10px] font-mono text-slate-500">2026-06-30</span>
              </div>
              
              {/* Calendar picker */}
              <div className="flex items-center gap-2 bg-[#111C2D] border border-slate-800 px-3 py-1.5 rounded-lg w-full sm:w-auto justify-between">
                <span className="text-xs text-slate-400 font-semibold">📅 Select Date:</span>
                <input
                  type="date"
                  min="2026-06-01"
                  max="2026-06-30"
                  value={currentPoint.date}
                  onChange={handleCalendarChange}
                  className="bg-transparent text-xs text-cyan-400 font-bold border-none outline-none cursor-pointer"
                />
              </div>
            </div>

            {/* Playback Controls */}
            <div className="flex flex-wrap items-center justify-between gap-4 border-t border-slate-800/80 pt-3">
              <div className="flex items-center gap-2">
                <button
                  onClick={() => setCurrentIndex(0)}
                  className="p-2 rounded bg-slate-850 hover:bg-slate-800 text-slate-300 text-xs font-bold transition-all border border-slate-800"
                  title="Rewind to Start"
                >
                  ⏮
                </button>
                <button
                  onClick={() => setCurrentIndex(c => Math.max(0, c - 1))}
                  className="p-2 rounded bg-slate-850 hover:bg-slate-800 text-slate-300 text-xs font-bold transition-all border border-slate-800"
                  title="Step Backward"
                >
                  ◀
                </button>
                <button
                  onClick={() => setIsPlaying(!isPlaying)}
                  className={`px-5 py-2 rounded text-xs font-bold transition-all ${
                    isPlaying
                      ? 'bg-amber-600 text-white shadow-lg shadow-amber-600/30'
                      : 'bg-cyan-600 text-white shadow-lg shadow-cyan-600/30'
                  }`}
                >
                  {isPlaying ? '⏸ Pause' : '▶ Play'}
                </button>
                <button
                  onClick={() => setCurrentIndex(c => Math.min(TIMELINE_DATA.length - 1, c + 1))}
                  className="p-2 rounded bg-slate-850 hover:bg-slate-800 text-slate-300 text-xs font-bold transition-all border border-slate-800"
                  title="Step Forward"
                >
                  ▶
                </button>
                <button
                  onClick={() => setCurrentIndex(TIMELINE_DATA.length - 1)}
                  className="p-2 rounded bg-slate-850 hover:bg-slate-800 text-slate-300 text-xs font-bold transition-all border border-slate-800"
                  title="Fast Forward to End"
                >
                  ⏭
                </button>
              </div>

              {/* Loop & Speed */}
              <div className="flex items-center gap-4">
                <label className="flex items-center gap-2 text-xs text-slate-400 cursor-pointer select-none">
                  <input
                    type="checkbox"
                    checked={loopPlayback}
                    onChange={(e) => setLoopPlayback(e.target.checked)}
                    className="rounded border-slate-800 text-cyan-600 focus:ring-cyan-500 bg-slate-900"
                  />
                  <span>Loop Replay</span>
                </label>

                <div className="flex items-center gap-1.5">
                  <span className="text-[10px] font-mono text-slate-400">Interval:</span>
                  {[
                    { label: '0.5s', val: 500 },
                    { label: '1.0s', val: 1000 },
                    { label: '2.0s', val: 2000 },
                  ].map((s) => (
                    <button
                      key={s.val}
                      onClick={() => setPlaySpeed(s.val)}
                      className={`px-2 py-1 rounded text-[10px] font-mono transition-all ${
                        playSpeed === s.val ? 'bg-cyan-950 text-cyan-400 border border-cyan-700' : 'bg-slate-850 text-slate-500 hover:text-slate-300'
                      }`}
                    >
                      {s.label}
                    </button>
                  ))}
                </div>
              </div>
            </div>
          </div>
        </div>

        {/* Sidebar: Comparison Panel & Grid List */}
        <div className="space-y-4">

          {/* Temporal Drift Comparison */}
          <div className="bg-[#111C2D] border border-slate-800 rounded-xl p-4 shadow-xl">
            <div className="flex justify-between items-center mb-3">
              <h3 className="text-sm font-bold text-slate-200">Temporal Drift Comparison</h3>
              <button
                onClick={() => setCompareMode(!compareMode)}
                className={`px-3 py-1 rounded text-xs font-bold transition-all ${
                  compareMode ? 'bg-cyan-600 text-white shadow-lg' : 'bg-slate-800 text-slate-400 hover:bg-slate-700'
                }`}
              >
                {compareMode ? 'Comparison ON' : 'Turn ON'}
              </button>
            </div>
            
            {!compareMode ? (
              <p className="text-xs text-slate-400 leading-relaxed">
                Comparison mode allows you to select two historical dates, compute geographical climate parameter drift, and identify areas showing risk progression.
              </p>
            ) : (
              <div className="space-y-3">
                <div className="grid grid-cols-2 gap-2 text-xs">
                  <div>
                    <label className="text-slate-500 block mb-1">Baseline Date A</label>
                    <select
                      value={compareDateA}
                      onChange={(e) => setCompareDateA(e.target.value)}
                      className="w-full bg-[#08111F] text-slate-300 border border-slate-800 p-1.5 rounded"
                    >
                      {TIMELINE_DATA.map((p) => (
                        <option key={p.date} value={p.date}>{p.date}</option>
                      ))}
                    </select>
                  </div>
                  <div>
                    <label className="text-slate-500 block mb-1">Target Date B</label>
                    <select
                      value={compareDateB}
                      onChange={(e) => setCompareDateB(e.target.value)}
                      className="w-full bg-[#08111F] text-slate-300 border border-slate-800 p-1.5 rounded"
                    >
                      {TIMELINE_DATA.map((p) => (
                        <option key={p.date} value={p.date}>{p.date}</option>
                      ))}
                    </select>
                  </div>
                </div>

                {driftReport && (
                  <div className="space-y-2 border-t border-slate-800 pt-3">
                    <div className="text-xs font-bold text-slate-400 mb-1">Aggregate Drift (B - A)</div>
                    <div className="grid grid-cols-3 gap-2 text-center text-xs">
                      <div className="bg-[#08111F] p-2 rounded border border-slate-800">
                        <div className="text-[10px] text-slate-500">Max Temp</div>
                        <div className={`font-bold mt-0.5 ${driftReport.tempDrift >= 0 ? 'text-rose-400' : 'text-emerald-400'}`}>
                          {driftReport.tempDrift >= 0 ? `+${driftReport.tempDrift}` : driftReport.tempDrift}°C
                        </div>
                      </div>
                      <div className="bg-[#08111F] p-2 rounded border border-slate-800">
                        <div className="text-[10px] text-slate-500">Rainfall</div>
                        <div className={`font-bold mt-0.5 ${driftReport.rainDrift >= 0 ? 'text-cyan-400' : 'text-indigo-400'}`}>
                          {driftReport.rainDrift >= 0 ? `+${driftReport.rainDrift}` : driftReport.rainDrift}mm
                        </div>
                      </div>
                      <div className="bg-[#08111F] p-2 rounded border border-slate-800">
                        <div className="text-[10px] text-slate-500">Risk Score</div>
                        <div className={`font-bold mt-0.5 ${driftReport.riskDrift >= 0 ? 'text-amber-400' : 'text-emerald-400'}`}>
                          {driftReport.riskDrift >= 0 ? `+${driftReport.riskDrift}` : driftReport.riskDrift}
                        </div>
                      </div>
                    </div>

                    <div className="text-xs font-bold text-slate-400 mt-3 mb-1">Per-Cell Grid Drifts</div>
                    <div className="space-y-1.5 max-h-40 overflow-y-auto pr-1">
                      {driftReport.grids.map((g) => (
                        <div key={g.grid_id} className="flex justify-between items-center text-xs bg-[#08111F] px-2.5 py-1.5 rounded border border-slate-800/80">
                          <span className="font-mono text-cyan-400 font-bold">{g.grid_id}</span>
                          <div className="flex gap-2">
                            <span className={g.temp_change >= 0 ? 'text-rose-400' : 'text-emerald-400'}>
                              {g.temp_change >= 0 ? `+${g.temp_change}` : g.temp_change}°C
                            </span>
                            <span className={g.rain_change >= 0 ? 'text-cyan-400' : 'text-indigo-400'}>
                              {g.rain_change >= 0 ? `+${g.rain_change}` : g.rain_change}mm
                            </span>
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            )}
          </div>

          {/* Active Grid Cells Inspection Panel */}
          <div className="bg-[#111C2D] border border-slate-800 rounded-xl p-4 shadow-xl">
            <h3 className="text-sm font-bold text-slate-200 mb-3">Grid State Snapshot ({currentPoint.date})</h3>
            <div className="space-y-2 max-h-60 overflow-y-auto">
              {Object.values(currentPoint.grids).map((g) => (
                <div key={g.grid_id} className="bg-[#08111F] p-3 rounded-lg border border-slate-800 flex justify-between items-center">
                  <div>
                    <div className="font-mono text-xs text-cyan-400 font-bold">{g.grid_id}</div>
                    <div className="text-[10px] text-slate-500 mt-0.5">
                      Rain: {g.rainfall}mm | Temp: {g.max_temp}°C
                    </div>
                  </div>
                  <span className={`px-2 py-0.5 rounded text-[10px] font-bold ${
                    g.status === 'CRITICAL' ? 'bg-red-950 text-red-400' : g.status === 'WARNING' ? 'bg-amber-950 text-amber-400' : 'bg-emerald-950 text-emerald-400'
                  }`}>
                    {g.status}
                  </span>
                </div>
              ))}
            </div>
          </div>

        </div>

      </div>

    </div>
  );
};

export default HistoricalTimeline;
