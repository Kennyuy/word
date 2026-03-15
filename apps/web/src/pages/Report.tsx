import { useState, useEffect } from 'react';
import { Card } from '@abandon/ui';
import { getWeeklyReport, getMonthlyReport, type ReportResponse } from '@/api/modules/stats';

export default function Report() {
  const [isLoading, setIsLoading] = useState(true);
  const [weeklyReport, setWeeklyReport] = useState<ReportResponse | null>(null);
  const [monthlyReport, setMonthlyReport] = useState<ReportResponse | null>(null);
  const [activeTab, setActiveTab] = useState<'weekly' | 'monthly'>('weekly');

  useEffect(() => {
    loadReports();
  }, []);

  const loadReports = async () => {
    try {
      setIsLoading(true);
      const [weekly, monthly] = await Promise.all([
        getWeeklyReport(),
        getMonthlyReport(),
      ]);
      setWeeklyReport(weekly);
      setMonthlyReport(monthly);
    } catch (e) {
      console.error('Failed to load reports:', e);
    } finally {
      setIsLoading(false);
    }
  };

  const currentReport = activeTab === 'weekly' ? weeklyReport : monthlyReport;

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
      <h1 className="text-xl sm:text-2xl font-bold text-gray-900">学习报告</h1>

      {/* 切换标签 */}
      <div className="mt-6 flex gap-2">
        <button
          onClick={() => setActiveTab('weekly')}
          className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors ${
            activeTab === 'weekly'
              ? 'bg-primary-600 text-white'
              : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
          }`}
        >
          周报告
        </button>
        <button
          onClick={() => setActiveTab('monthly')}
          className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors ${
            activeTab === 'monthly'
              ? 'bg-primary-600 text-white'
              : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
          }`}
        >
          月报告
        </button>
      </div>

      {currentReport && (
        <>
          {/* 时间范围 */}
          <p className="mt-4 text-sm text-gray-500">
            {new Date(currentReport.period_start).toLocaleDateString()} - {new Date(currentReport.period_end).toLocaleDateString()}
          </p>

          {/* 核心数据卡片 */}
          <div className="mt-6 grid grid-cols-2 sm:grid-cols-4 gap-3 sm:gap-4">
            <Card className="p-3 sm:p-4 text-center">
              <div className="text-2xl sm:text-3xl font-bold text-primary-600">{currentReport.total_learned}</div>
              <div className="text-xs sm:text-sm text-gray-500 mt-1">新学单词</div>
            </Card>
            <Card className="p-3 sm:p-4 text-center">
              <div className="text-2xl sm:text-3xl font-bold text-green-600">{currentReport.total_reviewed}</div>
              <div className="text-xs sm:text-sm text-gray-500 mt-1">复习次数</div>
            </Card>
            <Card className="p-3 sm:p-4 text-center">
              <div className="text-2xl sm:text-3xl font-bold text-blue-600">{currentReport.accuracy}%</div>
              <div className="text-xs sm:text-sm text-gray-500 mt-1">正确率</div>
            </Card>
            <Card className="p-3 sm:p-4 text-center">
              <div className="text-2xl sm:text-3xl font-bold text-orange-500">{Math.floor(currentReport.total_time / 60)}</div>
              <div className="text-xs sm:text-sm text-gray-500 mt-1">学习分钟</div>
            </Card>
          </div>

          {/* 学习亮点 */}
          <Card className="mt-6 p-4 sm:p-6">
            <h2 className="text-base sm:text-lg font-semibold text-gray-900">学习亮点</h2>
            <div className="mt-4 grid grid-cols-2 gap-4">
              <div className="flex items-center gap-3">
                <div className="w-10 h-10 rounded-full bg-green-100 flex items-center justify-center">
                  <span className="text-green-600 text-lg">🔥</span>
                </div>
                <div>
                  <div className="text-sm text-gray-500">连续学习</div>
                  <div className="font-bold text-gray-900">{currentReport.streak_days} 天</div>
                </div>
              </div>
              <div className="flex items-center gap-3">
                <div className="w-10 h-10 rounded-full bg-blue-100 flex items-center justify-center">
                  <span className="text-blue-600 text-lg">📅</span>
                </div>
                <div>
                  <div className="text-sm text-gray-500">活跃天数</div>
                  <div className="font-bold text-gray-900">{currentReport.active_days} 天</div>
                </div>
              </div>
              <div className="flex items-center gap-3">
                <div className="w-10 h-10 rounded-full bg-yellow-100 flex items-center justify-center">
                  <span className="text-yellow-600 text-lg">⭐</span>
                </div>
                <div>
                  <div className="text-sm text-gray-500">最佳正确率</div>
                  <div className="font-bold text-gray-900">{currentReport.best_accuracy}%</div>
                </div>
              </div>
              <div className="flex items-center gap-3">
                <div className="w-10 h-10 rounded-full bg-purple-100 flex items-center justify-center">
                  <span className="text-purple-600 text-lg">🎯</span>
                </div>
                <div>
                  <div className="text-sm text-gray-500">最佳学习日</div>
                  <div className="font-bold text-gray-900">
                    {currentReport.best_day ? new Date(currentReport.best_day).toLocaleDateString() : '-'}
                  </div>
                </div>
              </div>
            </div>
          </Card>

          {/* 学习建议 */}
          <Card className="mt-4 sm:mt-6 p-4 sm:p-6">
            <h2 className="text-base sm:text-lg font-semibold text-gray-900">学习建议</h2>
            <div className="mt-4 space-y-3">
              {currentReport.suggestions.length > 0 ? (
                currentReport.suggestions.map((suggestion, index) => (
                  <div key={index} className="flex items-start gap-3">
                    <div className="w-6 h-6 rounded-full bg-primary-100 flex items-center justify-center flex-shrink-0 mt-0.5">
                      <span className="text-primary-600 text-sm">{index + 1}</span>
                    </div>
                    <p className="text-sm sm:text-base text-gray-700">{suggestion}</p>
                  </div>
                ))
              ) : (
                <p className="text-gray-500">继续学习，获取更多个性化建议！</p>
              )}
            </div>
          </Card>

          {/* 学习趋势图占位 */}
          <Card className="mt-4 sm:mt-6 p-4 sm:p-6">
            <h2 className="text-base sm:text-lg font-semibold text-gray-900">学习趋势</h2>
            <div className="mt-4 h-48 bg-gray-50 rounded-lg flex items-center justify-center">
              <div className="text-center text-gray-400">
                <div className="text-4xl mb-2">📈</div>
                <p className="text-sm">学习曲线图表</p>
                <p className="text-xs mt-1">需要引入Chart.js或ECharts</p>
              </div>
            </div>
          </Card>
        </>
      )}
    </div>
  );
}