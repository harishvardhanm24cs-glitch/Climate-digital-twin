import React from 'react';

interface QualityGaugeProps {
  label: string;
  score: number;
  size?: 'sm' | 'lg';
  color?: 'cyan' | 'emerald' | 'amber' | 'rose' | 'violet';
}

const COLOR_MAP = {
  cyan:    { stroke: '#06b6d4', text: 'text-cyan-400',    bg: 'text-cyan-400' },
  emerald: { stroke: '#10b981', text: 'text-emerald-400', bg: 'text-emerald-400' },
  amber:   { stroke: '#f59e0b', text: 'text-amber-400',   bg: 'text-amber-400' },
  rose:    { stroke: '#f43f5e', text: 'text-rose-400',     bg: 'text-rose-400' },
  violet:  { stroke: '#8b5cf6', text: 'text-violet-400',  bg: 'text-violet-400' },
};

const STATUS_COLOR = (score: number) => {
  if (score >= 95) return 'emerald';
  if (score >= 80) return 'cyan';
  if (score >= 60) return 'amber';
  return 'rose';
};

export const QualityGauge: React.FC<QualityGaugeProps> = ({
  label, score, size = 'sm', color
}) => {
  const resolvedColor = color ?? (STATUS_COLOR(score) as keyof typeof COLOR_MAP);
  const cfg = COLOR_MAP[resolvedColor];
  const r = size === 'lg' ? 52 : 34;
  const cx = size === 'lg' ? 60 : 40;
  const cy = size === 'lg' ? 60 : 40;
  const viewBox = size === 'lg' ? '0 0 120 120' : '0 0 80 80';
  const strokeWidth = size === 'lg' ? 9 : 6;
  const circumference = 2 * Math.PI * r;
  const offset = circumference - (score / 100) * circumference;

  return (
    <div className="flex flex-col items-center gap-1.5">
      <svg viewBox={viewBox} className={size === 'lg' ? 'w-28 h-28' : 'w-20 h-20'}>
        {/* Background track */}
        <circle
          cx={cx} cy={cy} r={r}
          fill="none"
          stroke="#1E293B"
          strokeWidth={strokeWidth}
        />
        {/* Progress arc */}
        <circle
          cx={cx} cy={cy} r={r}
          fill="none"
          stroke={cfg.stroke}
          strokeWidth={strokeWidth}
          strokeLinecap="round"
          strokeDasharray={circumference}
          strokeDashoffset={offset}
          transform={`rotate(-90 ${cx} ${cy})`}
          style={{ transition: 'stroke-dashoffset 0.8s ease' }}
        />
        <text
          x={cx} y={cy}
          textAnchor="middle"
          dominantBaseline="central"
          className={`font-black font-mono fill-current ${cfg.text}`}
          fontSize={size === 'lg' ? 16 : 11}
        >
          {score}%
        </text>
      </svg>
      <span className="text-[10px] text-slate-400 font-semibold text-center leading-tight max-w-[80px]">
        {label}
      </span>
    </div>
  );
};
export default QualityGauge;
