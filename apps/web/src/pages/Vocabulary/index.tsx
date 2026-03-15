import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { SearchBar, Card, Badge, Button } from '@abandon/ui';
import { getWordBooks, getMyWordBooks, type WordBook, type UserWordBook } from '@/api/modules/words';

export default function VocabularyList() {
  const navigate = useNavigate();
  const [searchQuery, setSearchQuery] = useState('');
  const [isLoading, setIsLoading] = useState(true);
  const [allBooks, setAllBooks] = useState<WordBook[]>([]);
  const [userBooks, setUserBooks] = useState<UserWordBook[]>([]);

  // 加载数据
  useEffect(() => {
    async function loadData() {
      try {
        setIsLoading(true);
        const [booksRes, myBooks] = await Promise.all([
          getWordBooks({ page: 1, page_size: 20 }),
          getMyWordBooks(),
        ]);
        setAllBooks(booksRes.items);
        setUserBooks(myBooks);
      } catch (e) {
        console.error('Failed to load vocabulary:', e);
      } finally {
        setIsLoading(false);
      }
    }
    loadData();
  }, []);

  const filteredBooks = allBooks.filter((book) =>
    book.name.toLowerCase().includes(searchQuery.toLowerCase())
  );

  const getUserProgress = (bookId: number) => {
    const userBook = userBooks.find((ub) => ub.book_id === bookId);
    return userBook?.progress ?? 0;
  };

  const getUserDailyGoal = (bookId: number) => {
    const userBook = userBooks.find((ub) => ub.book_id === bookId);
    return userBook?.daily_goal;
  };

  // 加载中状态
  if (isLoading) {
    return (
      <div className="py-8">
        <div className="flex items-center justify-center min-h-[40vh]">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600"></div>
        </div>
      </div>
    );
  }

  return (
    <div className="py-4 sm:py-8 px-4 sm:px-0">
      {/* 头部 - 响应式 */}
      <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-xl sm:text-2xl font-bold text-gray-900">词库</h1>
          <p className="mt-1 text-sm sm:text-base text-gray-600">选择你想学习的词书</p>
        </div>
        <div className="w-full sm:w-64">
          <SearchBar
            value={searchQuery}
            onChange={setSearchQuery}
            placeholder="搜索词书..."
          />
        </div>
      </div>

      {/* 我的词书 */}
      {userBooks.length > 0 && (
        <section className="mt-6 sm:mt-8">
          <h2 className="text-base sm:text-lg font-semibold text-gray-900">正在学习</h2>
          <div className="mt-3 sm:mt-4 grid gap-3 sm:gap-4 grid-cols-1 sm:grid-cols-2 lg:grid-cols-3">
            {userBooks.map((userBook) => {
              const book = allBooks.find((b) => b.id === userBook.book_id);
              if (!book) return null;
              return (
                <WordBookCard
                  key={userBook.id}
                  book={book}
                  progress={userBook.progress}
                  dailyGoal={userBook.daily_goal}
                  onClick={() => navigate(`/vocabulary/${book.id}`)}
                />
              );
            })}
          </div>
        </section>
      )}

      {/* 全部词书 */}
      <section className="mt-8 sm:mt-10">
        <h2 className="text-base sm:text-lg font-semibold text-gray-900">全部词书</h2>
        <div className="mt-3 sm:mt-4 grid gap-3 sm:gap-4 grid-cols-1 sm:grid-cols-2 lg:grid-cols-3">
          {filteredBooks.map((book) => (
            <WordBookCard
              key={book.id}
              book={book}
              progress={getUserProgress(book.id)}
              dailyGoal={getUserDailyGoal(book.id)}
              onClick={() => navigate(`/vocabulary/${book.id}`)}
            />
          ))}
        </div>

        {/* 无结果 */}
        {filteredBooks.length === 0 && searchQuery && (
          <div className="text-center py-12">
            <div className="text-5xl mb-4">🔍</div>
            <h3 className="text-base sm:text-lg font-medium text-gray-900">未找到匹配的词书</h3>
            <p className="mt-2 text-sm text-gray-500">尝试其他关键词</p>
          </div>
        )}
      </section>
    </div>
  );
}

interface WordBookCardProps {
  book: WordBook;
  progress?: number;
  dailyGoal?: number;
  onClick: () => void;
}

function WordBookCard({ book, progress = 0, dailyGoal, onClick }: WordBookCardProps) {
  const isLearning = progress > 0;

  return (
    <Card className="cursor-pointer hover:shadow-md transition-shadow active:scale-[0.98]" onClick={onClick}>
      <div className="p-3 sm:p-4">
        <div className="flex items-start justify-between gap-2">
          <div className="flex-1 min-w-0">
            <h3 className="text-base sm:text-lg font-semibold text-gray-900 truncate">{book.name}</h3>
            {book.description && (
              <p className="mt-1 text-xs sm:text-sm text-gray-500 line-clamp-2">{book.description}</p>
            )}
          </div>
          {isLearning && (
            <Badge variant="primary" size="sm" className="flex-shrink-0">
              学习中
            </Badge>
          )}
        </div>

        <div className="mt-3 sm:mt-4 flex items-center gap-3 sm:gap-4 text-xs sm:text-sm text-gray-500">
          <span>{book.word_count} 词</span>
          {dailyGoal && <span>每日 {dailyGoal} 词</span>}
        </div>

        {isLearning && (
          <div className="mt-3 sm:mt-4">
            <div className="flex justify-between text-xs sm:text-sm text-gray-600 mb-1">
              <span>学习进度</span>
              <span>{progress}%</span>
            </div>
            <div className="h-1.5 sm:h-2 bg-gray-200 rounded-full overflow-hidden">
              <div
                className="h-full bg-primary-500 rounded-full transition-all"
                style={{ width: `${progress}%` }}
              />
            </div>
          </div>
        )}

        {!isLearning && (
          <Button
            variant="primary"
            size="sm"
            className="mt-3 sm:mt-4 w-full text-xs sm:text-sm"
            onClick={(e) => {
              e.stopPropagation();
              // TODO: 添加到学习列表
            }}
          >
            添加到学习
          </Button>
        )}
      </div>
    </Card>
  );
}