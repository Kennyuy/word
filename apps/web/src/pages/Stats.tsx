import { useState, useEffect } from 'react';
import { Card } from '@abandon/ui';
import {
  getWeeklyStats,
  type WeeklyStats,
} from '@/api/modules/stats';
import { getLearningStats, getCalendar, type LearningStats, type CalendarDay } from '@/api/modules/learning';

export default function Stats() {
  const [isLoading, setIsLoading] = useState(true);
  const [overview, setOverview] = useState<LearningStats | null>(null);
  const [weeklyStats, setWeeklyStats] = useState<WeeklyStats | null>(null);
  const [calendar, setCalendar] = useState<CalendarDay[]>([]);
  const [activeTab, setActiveTab] = useState<'week' | 'month' | 'year'>('week');

  useEffect(() => {
    async function loadData() {
      try {
        setIsLoading(true);
        const [overviewData, weeklyData, calendarData] = await Promise.all([
          getLearningStats(),
          getWeeklyStats(),
          getCalendar(new Date().getFullYear(), new Date().getMonth() + 1),
        ]);
        setOverview(overviewData);
        setWeeklyStats(weeklyData);
        setCalendar(calendarData);
      } catch (e) {
        console.error('Failed to load stats:', e);
      } finally {
        setIsLoading(false);
      }
    }
    loadData();
  }, []);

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
      <h1 className="text-xl sm:text-2xl font-bold text-gray-900">学习统计</h1>

      {/* 统计概览卡片 */}
      <div className="mt-6 grid grid-cols-2 sm:grid-cols-4 gap-3 sm:gap-4">
        <Card className="p-3 sm:p-4 text-center">
          <div className="text-2xl sm:text-3xl font-bold text-primary-600">{overview?.total_words || 0}</div>
          <div className="text-xs sm:text-sm text-gray-500 mt-1">已学单词</div>
        </Card>
        <Card className="p-3 sm:p-4 text-center">
          <div className="text-2xl sm:text-3xl font-bold text-green-600">{overview?.mastered_words || 0}</div>
          <div className="text-xs sm:text-sm text-gray-500 mt-1">已掌握</div>
        </Card>
        <Card className="p-3 sm:p-4 text-center">
          <div className="text-2xl sm:text-3xl font-bold text-orange-500">{overview?.current_streak || 0}</div>
          <div className="text-xs sm:text-sm text-gray-500 mt-1">连续天数</div>
        </Card>
        <Card className="p-3 sm:p-4 text-center">
          <div className="text-2xl sm:text-3xl font-bold text-blue-600">{overview?.accuracy || 0}%</div>
          <div className="text-xs sm:text-sm text-gray-500 mt-1">正确率</div>
        </Card>
      </div>

      {/* 时间切换标签 */}
      <div className="mt-6 sm:mt-8 flex gap-2">
        {(['week', 'month', 'year'] as const).map((tab) => (
          <button
            key={tab}
            onClick={() => setActiveTab(tab)}
            className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors ${
              activeTab === tab
                ? 'bg-primary-600 text-white'
                : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
            }`}
          >
            {tab === 'week' ? '本周' : tab === 'month' ? '本月' : '本年'}
          </button>
        ))}
      </div>

      {/* 本周详情 */}
      {weeklyStats && (
        <Card className="mt-4 sm:mt-6 p-4 sm:p-6">
          <h2 className="text-base sm:text-lg font-semibold text-gray-900">
            {activeTab === 'week' ? '本周学习' : activeTab === 'month' ? '本月学习' : '本年学习'}
          </h2>
          <div className="mt-4 grid grid-cols-2 sm:grid-cols-4 gap-4">
            <div>
              <div className="text-xl sm:text-2xl font-bold text-gray-900">{weeklyStats.total_learned}</div>
              <div className="text-xs sm:text-sm text-gray-500">新学单词</div>
            </div>
            <div>
              <div className="text-xl sm:text-2xl font-bold text-gray-900">{weeklyStats.total_reviewed}</div>
              <div className="text-xs sm:text-sm text-gray-500">复习次数</div>
            </div>
            <div>
              <div className="text-xl sm:text-2xl font-bold text-gray-900">{weeklyStats.accuracy}%</div>
              <div className="text-xs sm:text-sm text-gray-500">正确率</div>
            </div>
            <div>
              <div className="text-xl sm:text-2xl font-bold text-gray-900">{Math.floor(weeklyStats.total_time / 60)}分钟</div>
              <div className="text-xs sm:text-sm text-gray-500">学习时长</div>
            </div>
          </div>

          {/* 进度条 */}
          <div className="mt-6">
            <div className="flex justify-between text-sm text-gray-600 mb-2">
              <span>每日目标完成度</span>
              <span>{weeklyStats.goal_achieved_days}/{weeklyStats.active_days}天</span>
            </div>
            <div className="h-3 bg-gray-200 rounded-full overflow-hidden">
              <div
                className="h-full bg-gradient-to-r from-primary-500 to-green-500 rounded-full transition-all"
                style={{ width: `${weeklyStats.active_days > 0 ? (weeklyStats.goal_achieved_days / weeklyStats.active_days) * 100 : 0}%` }}
              />
            </div>
          </div>
        </Card>
      )}

      {/* 打卡日历 */}
      <Card className="mt-4 sm:mt-6 p-4 sm:p-6">
        <h2 className="text-base sm:text-lg font-semibold text-gray-900">学习日历</h2>
        <div className="mt-4">
          <CalendarGrid calendar={calendar} />
        </div>
      </Card>

      {/* 学习统计详情 */}
      {overview && (
        <div className="mt-4 sm:mt-6 grid gap-4 sm:grid-cols-2">
          <Card className="p-4">
            <h3 className="font-semibold text-gray-900">学习进度</h3>
            <div className="mt-4 space-y-3">
              <ProgressBar label="新词" value={overview.new_words} max={overview.total_words} color="bg-blue-500" />
              <ProgressBar label="学习中" value={overview.learning_words} max={overview.total_words} color="bg-yellow-500" />
              <ProgressBar label="已掌握" value={overview.mastered_words} max={overview.total_words} color="bg-green-500" />
            </div>
          </Card>
          <Card className="p-4">
            <h3 className="font-semibold text-gray-900">学习记录</h3>
            <div className="mt-4 space-y-2">
              <div className="flex justify-between text-sm">
                <span className="text-gray-500">总学习天数</span>
                <span className="font-medium">{overview.total_days}天</span>
              </div>
              <div className="flex justify-between text-sm">
                <span className="text-gray-500">最长连续</span>
                <span className="font-medium">{overview.longest_streak}天</span>
              </div>
              <div className="flex justify-between text-sm">
                <span className="text-gray-500">总学习时长</span>
                <span className="font-medium">{Math.floor((overview.total_study_time || 0) / 60)}分钟</span>
              </div>
            </div>
          </Card>
        </div>
      )}
    </div>
  );
}

// 进度条组件
function ProgressBar({ label, value, max, color }: { label: string; value: number; max: number; color: string }) {
  const percentage = max > 0 ? (value / max) * 100 : 0;
  return (
    <div>
      <div className="flex justify-between text-sm mb-1">
        <span className="text-gray-600">{label}</span>
        <span className="text-gray-900 font-medium">{value}</span>
      </div>
      <div className="h-2 bg-gray-200 rounded-full overflow-hidden">
        <div className={`h-full ${color} rounded-full transition-all`} style={{ width: `${percentage}%` }} />
      </div>
    </div>
  );
}

// 日历网格组件
function CalendarGrid({ calendar }: { calendar: CalendarDay[] }) {
  const today = new Date().toISOString().split('T')[0];

  return (
    <div className="grid grid-cols-7 gap-1">
      {/* 星期标题 */}
      {['日', '一', '二', '三', '四', '五', '六'].map((day) => (
        <div key={day} className="text-center text-xs text-gray-400 py-1">{day}</div>
      ))}
      {/* 日期格子 */}
      {calendar.map((day, index) => {
        const isToday = day.date === today;
        const intensity = day.has_record
          ? Math.min(day.words_learned + day.words_reviewed, 20) / 20
          : 0;

        return (
          <div
            key={index}
            className={`
              aspect-square rounded-sm flex items-center justify-center text-xs
              ${isToday ? 'ring-2 ring-primary-500' : ''}
              ${day.has_record ? 'bg-green-100 text-green-800' : 'bg-gray-50 text-gray-400'}
            `}
            style={{
              backgroundColor: day.has_record
                ? `rgba(34, 197, 94, ${0.2 + intensity * 0.6})`
                : undefined,
            }}
            title={`${day.date}: 学习${day.words_learned}词，复习${day.words_reviewed}次`}
          >
            {new Date(day.date).getDate()}
          </div>
        );
      })}
    </div>
  );
}