import { useMemo } from 'react';
import type { LearningCurvePoint } from '@/api/modules/stats';

interface LearningCurveProps {
  data: LearningCurvePoint[];
  height?: number;
}

export default function LearningCurve({ data, height = 200 }: LearningCurveProps) {
  const maxLearned = useMemo(() => Math.max(...data.map((d) => d.words_learned), 1), [data]);
  const maxReviewed = useMemo(() => Math.max(...data.map((d) => d.words_reviewed), 1), [data]);
  const maxValue = Math.max(maxLearned, maxReviewed);

  const generatePath = (values: number[], max: number) => {
    if (values.length === 0) return '';
    const width = 100;
    const svgHeight = 100;
    const xStep = width / (values.length - 1 || 1);
    return values
      .map((v, i) => {
        const x = i * xStep;
        const y = svgHeight - (v / max) * svgHeight;
        return `${i === 0 ? 'M' : 'L'} ${x} ${y}`;
      })
      .join(' ');
  };

  const learnedPath = generatePath(data.map((d) => d.words_learned), maxValue);
  const reviewedPath = generatePath(data.map((d) => d.words_reviewed), maxValue);

  if (data.length === 0) {
    return (
      <div className="bg-gray-50 rounded-lg flex items-center justify-center" style={{ height }}>
        <p className="text-gray-400">暂无数据</p>
      </div>
    );
  }

  return (
    <div style={{ height }}>
      <div className="flex gap-4 mb-2">
        <div className="flex items-center gap-2">
          <div className="w-3 h-3 rounded-full bg-primary-500" />
          <span className="text-xs text-gray-600">新学</span>
        </div>
        <div className="flex items-center gap-2">
          <div className="w-3 h-3 rounded-full bg-green-500" />
          <span className="text-xs text-gray-600">复习</span>
        </div>
      </div>
      <svg viewBox="0 0 100 100" preserveAspectRatio="none" className="w-full" style={{ height: height - 30 }}>
        <line x1="0" y1="25" x2="100" y2="25" stroke="#e5e7eb" strokeWidth="0.5" />
        <line x1="0" y1="50" x2="100" y2="50" stroke="#e5e7eb" strokeWidth="0.5" />
        <line x1="0" y1="75" x2="100" y2="75" stroke="#e5e7eb" strokeWidth="0.5" />
        <path d={learnedPath} fill="none" stroke="#6366f1" strokeWidth="2" vectorEffect="non-scaling-stroke" />
        <path d={reviewedPath} fill="none" stroke="#22c55e" strokeWidth="2" vectorEffect="non-scaling-stroke" strokeDasharray="4 2" />
      </svg>
    </div>
  );
}
