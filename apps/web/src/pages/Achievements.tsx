import { useState, useEffect } from 'react';
import { Card, Badge } from '@abandon/ui';
import { getAchievements, checkAchievements, type Achievement } from '@/api/modules/stats';

export default function Achievements() {
  const [isLoading, setIsLoading] = useState(true);
  const [achievements, setAchievements] = useState<Achievement[]>([]);
  const [newlyUnlocked, setNewlyUnlocked] = useState<Achievement[]>([]);

  useEffect(() => {
    loadAchievements();
  }, []);

  const loadAchievements = async () => {
    try {
      setIsLoading(true);
      const data = await getAchievements();
      setAchievements(data);
    } catch (e) {
      console.error('Failed to load achievements:', e);
    } finally {
      setIsLoading(false);
    }
  };

  const handleCheck = async () => {
    try {
      const unlocked = await checkAchievements();
      if (unlocked.length > 0) {
        setNewlyUnlocked(unlocked);
        setAchievements((prev) =>
          prev.map((a) => {
            const unlockedAchievement = unlocked.find((u) => u.id === a.id);
            return unlockedAchievement ? { ...a, unlocked: true } : a;
          })
        );
      }
    } catch (e) {
      console.error('Failed to check achievements:', e);
    }
  };

  // 分类成就
  const categories = {
    vocabulary: achievements.filter((a) => a.code.startsWith('vocab_')),
    streak: achievements.filter((a) => a.code.startsWith('streak_')),
    accuracy: achievements.filter((a) => a.code.startsWith('accuracy_')),
    special: achievements.filter((a) => a.code.startsWith('special_')),
  };

  const unlockedCount = achievements.filter((a) => a.unlocked).length;
  const totalPoints = achievements.filter((a) => a.unlocked).reduce((sum, a) => sum + a.points, 0);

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
      <h1 className="text-xl sm:text-2xl font-bold text-gray-900">成就</h1>

      {/* 成就统计 */}
      <div className="mt-6 grid grid-cols-2 gap-4">
        <Card className="p-4 text-center">
          <div className="text-3xl font-bold text-primary-600">{unlockedCount}/{achievements.length}</div>
          <div className="text-sm text-gray-500 mt-1">已解锁成就</div>
        </Card>
        <Card className="p-4 text-center">
          <div className="text-3xl font-bold text-yellow-500">{totalPoints}</div>
          <div className="text-sm text-gray-500 mt-1">总积分</div>
        </Card>
      </div>

      {/* 检查新成就按钮 */}
      <button
        onClick={handleCheck}
        className="mt-6 w-full sm:w-auto rounded-md bg-primary-600 px-6 py-2 text-sm font-medium text-white hover:bg-primary-700"
      >
        检查新成就
      </button>

      {/* 新解锁成就提示 */}
      {newlyUnlocked.length > 0 && (
        <Card className="mt-4 p-4 bg-gradient-to-r from-yellow-50 to-orange-50 border-yellow-200">
          <h3 className="font-semibold text-yellow-800">🎉 恭喜解锁新成就！</h3>
          <div className="mt-2 space-y-2">
            {newlyUnlocked.map((a) => (
              <div key={a.id} className="flex items-center gap-2">
                <span className="text-2xl">{a.icon || '🏆'}</span>
                <div>
                  <div className="font-medium text-gray-900">{a.name}</div>
                  <div className="text-sm text-gray-600">{a.description}</div>
                </div>
              </div>
            ))}
          </div>
          <button
            onClick={() => setNewlyUnlocked([])}
            className="mt-3 text-sm text-primary-600 hover:text-primary-700"
          >
            关闭
          </button>
        </Card>
      )}

      {/* 成就分类展示 */}
      <div className="mt-6 sm:mt-8 space-y-6">
        <AchievementCategory title="📚 词汇成就" achievements={categories.vocabulary} />
        <AchievementCategory title="🔥 坚持成就" achievements={categories.streak} />
        <AchievementCategory title="🎯 准确成就" achievements={categories.accuracy} />
        <AchievementCategory title="⭐ 特殊成就" achievements={categories.special} />
      </div>
    </div>
  );
}

// 成就分类组件
function AchievementCategory({ title, achievements }: { title: string; achievements: Achievement[] }) {
  if (achievements.length === 0) return null;

  return (
    <div>
      <h2 className="text-lg font-semibold text-gray-900">{title}</h2>
      <div className="mt-3 grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
        {achievements.map((achievement) => (
          <Card
            key={achievement.id}
            className={`p-4 transition-all ${
              achievement.unlocked
                ? 'bg-gradient-to-br from-white to-primary-50 border-primary-200'
                : 'bg-gray-50 opacity-60'
            }`}
          >
            <div className="flex items-start gap-3">
              <div className={`text-3xl ${achievement.unlocked ? '' : 'grayscale'}`}>
                {achievement.icon || '🏆'}
              </div>
              <div className="flex-1 min-w-0">
                <div className="flex items-center gap-2">
                  <h3 className="font-semibold text-gray-900 truncate">{achievement.name}</h3>
                  {achievement.unlocked && (
                    <Badge variant="success" size="sm">已解锁</Badge>
                  )}
                </div>
                <p className="mt-1 text-sm text-gray-600">{achievement.description}</p>
                <div className="mt-2 text-xs text-primary-600 font-medium">+{achievement.points} 积分</div>
              </div>
            </div>
          </Card>
        ))}
      </div>
    </div>
  );
}