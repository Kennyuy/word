import { useState, useEffect, useCallback } from 'react';
import { Link } from 'react-router-dom';
import { SearchBar, Card, Button, Badge } from '@abandon/ui';
import {
  getFavorites,
  removeFromFavorites,
} from '@/api/modules/favorites';
import type { Word } from '@/api/modules/words';

export default function Favorites() {
  const [searchQuery, setSearchQuery] = useState('');
  const [activeTab, setActiveTab] = useState('all');
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  // 生词本数据
  const [favoriteWords, setFavoriteWords] = useState<Word[]>([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const pageSize = 20;

  // 加载生词本数据
  const loadFavorites = useCallback(async () => {
    try {
      setIsLoading(true);
      const response = await getFavorites({ page, page_size: pageSize });
      setFavoriteWords(response.items);
      setTotal(response.total);
      setError(null);
    } catch (e) {
      console.error('Failed to load favorites:', e);
      setError('加载生词本失败');
    } finally {
      setIsLoading(false);
    }
  }, [page]);

  useEffect(() => {
    loadFavorites();
  }, [loadFavorites]);

  // 从生词本移除
  const handleRemove = async (wordId: number) => {
    try {
      await removeFromFavorites(wordId);
      setFavoriteWords((prev) => prev.filter((w) => w.id !== wordId));
      setTotal((prev) => Math.max(0, prev - 1));
    } catch (e) {
      console.error('Failed to remove from favorites:', e);
    }
  };

  // 搜索过滤
  const filteredWords = favoriteWords.filter((word) => {
    if (!searchQuery) return true;
    return word.word.toLowerCase().includes(searchQuery.toLowerCase());
  });

  const tabs = [
    { key: 'all', label: '全部' },
    { key: 'recent', label: '最近添加' },
    { key: 'mastered', label: '已掌握' },
  ];

  // 加载中状态
  if (isLoading && favoriteWords.length === 0) {
    return (
      <div className="py-8">
        <div className="flex items-center justify-center min-h-[40vh]">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600"></div>
        </div>
      </div>
    );
  }

  // 错误状态
  if (error && favoriteWords.length === 0) {
    return (
      <div className="py-8">
        <div className="text-center py-16">
          <div className="text-6xl mb-4">😕</div>
          <h3 className="text-lg font-medium text-gray-900">{error}</h3>
          <Button className="mt-4" onClick={loadFavorites}>
            重新加载
          </Button>
        </div>
      </div>
    );
  }

  return (
    <div className="py-8">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">生词本</h1>
          <p className="mt-1 text-gray-600">共 {total} 个生词</p>
        </div>
        <div className="w-full sm:w-64">
          <SearchBar
            value={searchQuery}
            onChange={setSearchQuery}
            placeholder="搜索生词..."
          />
        </div>
      </div>

      {/* 标签页 */}
      <div className="mt-6 border-b border-gray-200 overflow-x-auto">
        <nav className="flex gap-8 min-w-max">
          {tabs.map((tab) => (
            <button
              key={tab.key}
              onClick={() => setActiveTab(tab.key)}
              className={`pb-3 text-sm font-medium border-b-2 transition-colors whitespace-nowrap ${
                activeTab === tab.key
                  ? 'border-primary-500 text-primary-600'
                  : 'border-transparent text-gray-500 hover:text-gray-700'
              }`}
            >
              {tab.label}
            </button>
          ))}
        </nav>
      </div>

      {/* 生词列表 */}
      <div className="mt-6">
        {filteredWords.length === 0 ? (
          <div className="text-center py-16">
            <div className="text-6xl mb-4">📚</div>
            <h3 className="text-lg font-medium text-gray-900">生词本为空</h3>
            <p className="mt-2 text-gray-500">在学习过程中添加生词到生词本</p>
            <Link
              to="/vocabulary"
              className="mt-4 inline-block rounded-md bg-primary-600 px-4 py-2 text-sm font-medium text-white hover:bg-primary-700"
            >
              去学习
            </Link>
          </div>
        ) : (
          <div className="space-y-4">
            {filteredWords.map((word) => (
              <Card key={word.id} className="hover:shadow-md transition-shadow">
                <div className="p-4 sm:p-6">
                  <div className="flex flex-col sm:flex-row sm:items-start sm:justify-between gap-4">
                    <div className="flex-1">
                      <div className="flex flex-wrap items-center gap-3">
                        <h3 className="text-lg font-semibold text-gray-900">
                          {word.word}
                        </h3>
                        {word.phonetic_us && (
                          <span className="text-sm text-gray-500">
                            /{word.phonetic_us}/
                          </span>
                        )}
                        {word.definitions[0]?.pos && (
                          <Badge variant="default" size="sm">
                            {word.definitions[0].pos}
                          </Badge>
                        )}
                      </div>

                      {word.definitions[0] && (
                        <div className="mt-2">
                          <p className="text-gray-900">
                            {word.definitions[0].definition}
                          </p>
                          {word.definitions[0].definition_cn && (
                            <p className="mt-1 text-gray-600">
                              {word.definitions[0].definition_cn}
                            </p>
                          )}
                        </div>
                      )}

                      {/* 额外释义 */}
                      {word.definitions.length > 1 && (
                        <div className="mt-3 pt-3 border-t border-gray-100">
                          {word.definitions.slice(1, 3).map((def, index) => (
                            <div key={def.id} className={index > 0 ? 'mt-2' : ''}>
                              <span className="text-sm text-gray-500">{def.pos} </span>
                              <span className="text-sm text-gray-700">{def.definition}</span>
                            </div>
                          ))}
                          {word.definitions.length > 3 && (
                            <p className="text-xs text-gray-400 mt-1">
                              还有 {word.definitions.length - 3} 个释义...
                            </p>
                          )}
                        </div>
                      )}
                    </div>

                    <div className="flex gap-2 sm:flex-col">
                      <Link
                        to={`/learn?word=${word.id}`}
                        className="flex-1 sm:flex-none"
                      >
                        <Button size="sm" variant="outline" className="w-full sm:w-auto">
                          学习
                        </Button>
                      </Link>
                      <Button
                        size="sm"
                        variant="ghost"
                        className="text-red-500 hover:text-red-600 hover:bg-red-50"
                        onClick={() => handleRemove(word.id)}
                      >
                        移除
                      </Button>
                    </div>
                  </div>
                </div>
              </Card>
            ))}
          </div>
        )}
      </div>

      {/* 分页 */}
      {total > pageSize && (
        <div className="mt-8 flex justify-center gap-2">
          <Button
            variant="outline"
            size="sm"
            disabled={page === 1}
            onClick={() => setPage((p) => Math.max(1, p - 1))}
          >
            上一页
          </Button>
          <span className="px-4 py-2 text-sm text-gray-600">
            {page} / {Math.ceil(total / pageSize)}
          </span>
          <Button
            variant="outline"
            size="sm"
            disabled={page >= Math.ceil(total / pageSize)}
            onClick={() => setPage((p) => p + 1)}
          >
            下一页
          </Button>
        </div>
      )}

      {/* 批量操作 */}
      {filteredWords.length > 0 && (
        <div className="mt-6 flex flex-col sm:flex-row gap-4">
          <Link to="/learn" className="flex-1 sm:flex-none">
            <Button variant="primary" className="w-full sm:w-auto">
              批量学习
            </Button>
          </Link>
          <Button variant="outline" className="flex-1 sm:flex-none">
            导出生词
          </Button>
        </div>
      )}
    </div>
  );
}