import { useParams, Link } from 'react-router-dom';
import { Button, SearchBar, WordCard, Tabs } from '@abandon/ui';
import { mockWordBookDetail, mockWords } from '@/mocks/data';

export default function VocabularyDetail() {
  const { id: _id } = useParams<{ id: string }>();
  const book = mockWordBookDetail;

  const tabs = [
    { key: 'all', label: '全部词汇' },
    { key: 'new', label: '生词' },
    { key: 'learning', label: '学习中' },
    { key: 'mastered', label: '已掌握' },
  ];

  return (
    <div className="py-8">
      <Link to="/vocabulary" className="text-primary-600 hover:text-primary-700">
        ← 返回词库
      </Link>

      <div className="mt-4 flex items-start justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">{book.name}</h1>
          {book.description && (
            <p className="mt-1 text-gray-600">{book.description}</p>
          )}
        </div>
        <Button variant="primary">开始学习</Button>
      </div>

      <div className="mt-6 flex gap-4">
        <StatCard label="总词汇" value={book.word_count} />
        <StatCard label="已学" value={1250} color="green" />
        <StatCard label="掌握" value={458} color="blue" />
        <StatCard label="生词" value={book.word_count - 1250} color="gray" />
      </div>

      <div className="mt-8">
        <div className="flex items-center justify-between mb-4">
          <Tabs tabs={tabs} defaultActiveKey="all" />
          <div className="w-64">
            <SearchBar placeholder="搜索单词..." />
          </div>
        </div>

        <div className="space-y-3">
          {mockWords.map((word) => (
            <WordCard
              key={word.id}
              word={word.word}
              phonetic={word.phonetic_us ?? undefined}
              definition={word.definitions[0]?.definition}
              translation={word.definitions[0]?.definition_cn ?? undefined}
              partOfSpeech={word.definitions[0]?.pos ?? undefined}
            >
              <div className="flex gap-2">
                <Button size="sm" variant="outline">
                  认识
                </Button>
                <Button size="sm" variant="ghost">
                  不认识
                </Button>
              </div>
            </WordCard>
          ))}
        </div>
      </div>
    </div>
  );
}

interface StatCardProps {
  label: string;
  value: number;
  color?: 'gray' | 'green' | 'blue';
}

function StatCard({ label, value, color = 'gray' }: StatCardProps) {
  const colorStyles = {
    gray: 'bg-gray-50 text-gray-900',
    green: 'bg-green-50 text-green-700',
    blue: 'bg-blue-50 text-blue-700',
  };

  return (
    <div className={`rounded-lg px-4 py-3 ${colorStyles[color]}`}>
      <div className="text-sm opacity-70">{label}</div>
      <div className="text-xl font-semibold">{value.toLocaleString()}</div>
    </div>
  );
}