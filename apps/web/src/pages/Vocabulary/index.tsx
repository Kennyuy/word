import { Link } from 'react-router-dom';

export default function VocabularyList() {
  return (
    <div className="py-8">
      <h1 className="text-2xl font-bold text-gray-900">词库</h1>
      <p className="mt-2 text-gray-600">选择你想学习的词书</p>

      <div className="mt-8 grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
        <VocabularyCard name="四级词汇" count={4500} progress={0} />
        <VocabularyCard name="六级词汇" count={5500} progress={0} />
        <VocabularyCard name="托福词汇" count={8000} progress={0} />
        <VocabularyCard name="雅思词汇" count={7000} progress={0} />
        <VocabularyCard name="GRE词汇" count={10000} progress={0} />
        <AddVocabularyCard />
      </div>
    </div>
  );
}

interface VocabularyCardProps {
  name: string;
  count: number;
  progress: number;
}

function VocabularyCard({ name, count, progress }: VocabularyCardProps) {
  return (
    <div className="rounded-lg border border-gray-200 bg-white p-6 shadow-sm hover:shadow-md transition-shadow cursor-pointer">
      <h3 className="text-lg font-semibold text-gray-900">{name}</h3>
      <p className="mt-1 text-sm text-gray-500">{count} 词</p>
      <div className="mt-4">
        <div className="flex justify-between text-sm text-gray-600 mb-1">
          <span>学习进度</span>
          <span>{Math.round(progress * 100)}%</span>
        </div>
        <div className="h-2 bg-gray-200 rounded-full overflow-hidden">
          <div
            className="h-full bg-primary-500 rounded-full transition-all"
            style={{ width: `${progress * 100}%` }}
          />
        </div>
      </div>
    </div>
  );
}

function AddVocabularyCard() {
  return (
    <div className="rounded-lg border-2 border-dashed border-gray-300 bg-gray-50 p-6 flex flex-col items-center justify-center cursor-pointer hover:border-primary-400 hover:bg-primary-50 transition-colors">
      <span className="text-3xl text-gray-400">+</span>
      <span className="mt-2 text-sm text-gray-500">添加词库</span>
    </div>
  );
}