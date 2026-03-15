interface AccuracyChartProps {
  data: {
    excellent: number;
    good: number;
    average: number;
    poor: number;
  };
}

export default function AccuracyChart({ data }: AccuracyChartProps) {
  const total = data.excellent + data.good + data.average + data.poor;
  
  if (total === 0) {
    return (
      <div className="bg-gray-50 rounded-lg flex items-center justify-center h-48">
        <p className="text-gray-400">暂无数据</p>
      </div>
    );
  }

  const segments = [
    { label: '优秀(90%+)', value: data.excellent, color: 'bg-green-500', percent: (data.excellent / total) * 100 },
    { label: '良好(70-89%)', value: data.good, color: 'bg-blue-500', percent: (data.good / total) * 100 },
    { label: '一般(50-69%)', value: data.average, color: 'bg-yellow-500', percent: (data.average / total) * 100 },
    { label: '较差(<50%)', value: data.poor, color: 'bg-red-500', percent: (data.poor / total) * 100 },
  ];

  return (
    <div>
      {/* 水平条形图 */}
      <div className="h-4 rounded-full overflow-hidden flex">
        {segments.map((seg, i) => (
          <div
            key={i}
            className={`h-full ${seg.color}`}
            style={{ width: `${seg.percent}%` }}
          />
        ))}
      </div>
      
      {/* 图例 */}
      <div className="mt-4 grid grid-cols-2 gap-2">
        {segments.map((seg, i) => (
          <div key={i} className="flex items-center gap-2">
            <div className={`w-3 h-3 rounded ${seg.color}`} />
            <span className="text-xs text-gray-600">{seg.label}</span>
            <span className="text-xs font-medium">{seg.value}</span>
          </div>
        ))}
      </div>
    </div>
  );
}
