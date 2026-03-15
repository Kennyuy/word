import { useState, useEffect } from 'react';
import { Card } from '@abandon/ui';
import { getLeaderboard, type LeaderboardResponse, type LeaderboardEntry } from '@/api/modules/stats';

export default function Leaderboard() {
  const [isLoading, setIsLoading] = useState(true);
  const [leaderboard, setLeaderboard] = useState<LeaderboardResponse | null>(null);
  const [period, setPeriod] = useState<'daily' | 'weekly' | 'monthly'>('weekly');
  const [type, setType] = useState<'words' | 'streak' | 'accuracy'>('words');

  useEffect(() => {
    loadLeaderboard();
  }, [period, type]);

  const loadLeaderboard = async () => {
    try {
      setIsLoading(true);
      const data = await getLeaderboard(period, type);
      setLeaderboard(data);
    } catch (e) {
      console.error('Failed to load leaderboard:', e);
    } finally {
      setIsLoading(false);
    }
  };

  const periodLabels = {
    daily: '今日',
    weekly: '本周',
    monthly: '本月',
  };

  const typeLabels = {
    words: '学习词汇',
    streak: '连续天数',
    accuracy: '正确率',
  };

  if (isLoading && !leaderboard) {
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
      <h1 className="text-xl sm:text-2xl font-bold text-gray-900">排行榜</h1>

      {/* 时间周期选择 */}
      <div className="mt-6 flex gap-2 overflow-x-auto pb-2">
        {(Object.keys(periodLabels) as Array<keyof typeof periodLabels>).map((p) => (
          <button
            key={p}
            onClick={() => setPeriod(p)}
            className={`px-4 py-2 rounded-lg text-sm font-medium whitespace-nowrap transition-colors ${
              period === p
                ? 'bg-primary-600 text-white'
                : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
            }`}
          >
            {periodLabels[p]}
          </button>
        ))}
      </div>

      {/* 排行类型选择 */}
      <div className="mt-3 flex gap-2 overflow-x-auto pb-2">
        {(Object.keys(typeLabels) as Array<keyof typeof typeLabels>).map((t) => (
          <button
            key={t}
            onClick={() => setType(t)}
            className={`px-4 py-2 rounded-lg text-sm font-medium whitespace-nowrap transition-colors ${
              type === t
                ? 'bg-primary-100 text-primary-700 border border-primary-300'
                : 'bg-white text-gray-600 border border-gray-200 hover:bg-gray-50'
            }`}
          >
            {typeLabels[t]}
          </button>
        ))}
      </div>

      {/* 我的排名 */}
      {leaderboard?.my_rank && (
        <Card className="mt-6 p-4 bg-gradient-to-r from-primary-50 to-blue-50 border-primary-200">
          <div className="flex items-center justify-between">
            <div>
              <span className="text-sm text-gray-600">我的排名</span>
              <div className="text-2xl font-bold text-primary-600">第 {leaderboard.my_rank} 名</div>
            </div>
            <div className="text-3xl">🏆</div>
          </div>
        </Card>
      )}

      {/* 排行榜列表 */}
      <div className="mt-6">
        {leaderboard?.entries.length === 0 ? (
          <div className="text-center py-12">
            <div className="text-5xl mb-4">📊</div>
            <h3 className="text-lg font-medium text-gray-900">暂无排名数据</h3>
            <p className="mt-2 text-gray-500">开始学习后即可参与排名</p>
          </div>
        ) : (
          <div className="space-y-2">
            {leaderboard?.entries.map((entry) => (
              <LeaderboardItem key={entry.user_id} entry={entry} type={type} />
            ))}
          </div>
        )}
      </div>

      {/* 更新时间 */}
      {leaderboard && (
        <p className="mt-6 text-center text-xs text-gray-400">
          更新时间：{new Date(leaderboard.updated_at).toLocaleString()}
        </p>
      )}
    </div>
  );
}

// 排行榜项组件
function LeaderboardItem({ entry, type }: { entry: LeaderboardEntry; type: string }) {
  const getRankStyle = (rank: number) => {
    if (rank === 1) return 'bg-yellow-100 text-yellow-700 border-yellow-300';
    if (rank === 2) return 'bg-gray-100 text-gray-600 border-gray-300';
    if (rank === 3) return 'bg-orange-100 text-orange-700 border-orange-300';
    return 'bg-white text-gray-700 border-gray-200';
  };

  const getRankIcon = (rank: number) => {
    if (rank === 1) return '🥇';
    if (rank === 2) return '🥈';
    if (rank === 3) return '🥉';
    return null;
  };

  const formatScore = (score: number, type: string) => {
    if (type === 'accuracy') return `${score.toFixed(1)}%`;
    return score.toString();
  };

  return (
    <Card className={`p-3 sm:p-4 ${entry.is_current_user ? 'ring-2 ring-primary-300 bg-primary-50' : ''}`}>
      <div className="flex items-center gap-3">
        {/* 排名 */}
        <div className={`w-8 h-8 sm:w-10 sm:h-10 rounded-full flex items-center justify-center font-bold text-sm sm:text-lg border ${getRankStyle(entry.rank)}`}>
          {getRankIcon(entry.rank) || entry.rank}
        </div>

        {/* 头像和用户名 */}
        <div className="flex-1 min-w-0">
          <div className="flex items-center gap-2">
            <div className="w-8 h-8 sm:w-10 sm:h-10 rounded-full bg-gray-200 flex items-center justify-center overflow-hidden">
              {entry.avatar_url ? (
                <img src={entry.avatar_url} alt="" className="w-full h-full object-cover" />
              ) : (
                <span className="text-gray-500 text-sm">{entry.username[0].toUpperCase()}</span>
              )}
            </div>
            <div>
              <div className="font-medium text-gray-900 truncate">
                {entry.username}
                {entry.is_current_user && (
                  <span className="ml-2 text-xs text-primary-600">(我)</span>
                )}
              </div>
            </div>
          </div>
        </div>

        {/* 分数 */}
        <div className="text-right">
          <div className="text-lg sm:text-xl font-bold text-primary-600">
            {formatScore(entry.score, type)}
          </div>
          <div className="text-xs text-gray-500">
            {type === 'words' ? '词汇' : type === 'streak' ? '天' : ''}
          </div>
        </div>
      </div>
    </Card>
  );
}