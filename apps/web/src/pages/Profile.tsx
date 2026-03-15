import { useAuthStore } from '@/store';
import { Card, ProgressRing, Badge } from '@abandon/ui';
import { mockLearningStats, mockAchievements } from '@/mocks/data';

export default function Profile() {
  const { user, logout } = useAuthStore();
  const stats = mockLearningStats;

  return (
    <div className="py-8">
      <h1 className="text-2xl font-bold text-gray-900">个人中心</h1>

      {/* 用户信息 */}
      <Card className="mt-6">
        <div className="p-6 flex items-center gap-4">
          <div className="h-16 w-16 rounded-full bg-primary-100 flex items-center justify-center">
            <span className="text-2xl font-bold text-primary-600">
              {user?.username?.charAt(0).toUpperCase() || 'U'}
            </span>
          </div>
          <div>
            <h2 className="text-lg font-semibold text-gray-900">{user?.username}</h2>
            <p className="text-sm text-gray-500">{user?.email}</p>
          </div>
        </div>
      </Card>

      {/* 学习统计 */}
      <div className="mt-6 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <StatCard
          label="已学单词"
          value={stats.total_words}
          subLabel={`掌握 ${stats.mastered_words}`}
        />
        <StatCard
          label="学习天数"
          value={stats.total_days}
          subLabel={`连续 ${stats.current_streak} 天`}
        />
        <StatCard
          label="学习时长"
          value={Math.floor(stats.total_study_time / 3600)}
          unit="小时"
        />
        <StatCard
          label="正确率"
          value={stats.accuracy}
          unit="%"
        />
      </div>

      {/* 学习进度 */}
      <Card className="mt-6">
        <div className="p-6">
          <h3 className="text-lg font-semibold text-gray-900">词汇掌握情况</h3>
          <div className="mt-4 flex items-center gap-8">
            <ProgressRing progress={(stats.mastered_words / stats.total_words) * 100} size={120} />
            <div className="flex-1 space-y-3">
              <ProgressBar
                label="已掌握"
                value={stats.mastered_words}
                max={stats.total_words}
                color="bg-green-500"
              />
              <ProgressBar
                label="学习中"
                value={stats.learning_words}
                max={stats.total_words}
                color="bg-yellow-500"
              />
              <ProgressBar
                label="生词"
                value={stats.new_words}
                max={stats.total_words}
                color="bg-gray-300"
              />
            </div>
          </div>
        </div>
      </Card>

      {/* 成就徽章 */}
      <Card className="mt-6">
        <div className="p-6">
          <h3 className="text-lg font-semibold text-gray-900">成就徽章</h3>
          <div className="mt-4 grid grid-cols-2 gap-4 sm:grid-cols-3 lg:grid-cols-5">
            {mockAchievements.map((achievement) => (
              <div
                key={achievement.id}
                className={`rounded-lg border p-4 text-center ${
                  achievement.unlocked
                    ? 'border-primary-200 bg-primary-50'
                    : 'border-gray-200 bg-gray-50 opacity-50'
                }`}
              >
                <div className="text-3xl">{achievement.icon}</div>
                <div className="mt-2 text-sm font-medium text-gray-900">{achievement.name}</div>
                <div className="mt-1 text-xs text-gray-500">{achievement.description}</div>
                {achievement.unlocked && (
                  <Badge variant="success" size="sm" className="mt-2">
                    +{achievement.points} 积分
                  </Badge>
                )}
              </div>
            ))}
          </div>
        </div>
      </Card>

      {/* 退出登录 */}
      <div className="mt-6">
        <button
          onClick={logout}
          className="w-full rounded-md border border-gray-300 bg-white px-4 py-2 text-sm font-medium text-gray-700 hover:bg-gray-50"
        >
          退出登录
        </button>
      </div>
    </div>
  );
}

interface StatCardProps {
  label: string;
  value: number;
  unit?: string;
  subLabel?: string;
}

function StatCard({ label, value, unit = '', subLabel }: StatCardProps) {
  return (
    <Card>
      <div className="p-4 text-center">
        <div className="text-2xl font-bold text-gray-900">
          {value.toLocaleString()}
          {unit}
        </div>
        <div className="text-sm text-gray-500">{label}</div>
        {subLabel && <div className="mt-1 text-xs text-primary-600">{subLabel}</div>}
      </div>
    </Card>
  );
}

interface ProgressBarProps {
  label: string;
  value: number;
  max: number;
  color: string;
}

function ProgressBar({ label, value, max, color }: ProgressBarProps) {
  const percentage = (value / max) * 100;

  return (
    <div>
      <div className="flex justify-between text-sm text-gray-600 mb-1">
        <span>{label}</span>
        <span>{value}</span>
      </div>
      <div className="h-2 bg-gray-200 rounded-full overflow-hidden">
        <div className={`h-full ${color} rounded-full`} style={{ width: `${percentage}%` }} />
      </div>
    </div>
  );
}