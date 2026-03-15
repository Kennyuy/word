import { useLocation, useNavigate } from 'react-router-dom';
import { Button, Card } from '@abandon/ui';
import type { SessionResult } from '@/api/modules/learning';

interface LearningResultData {
  totalWords: number;
  correctCount: number;
  wrongCount: number;
  accuracy: number;
  totalTime: number;
  mode: 'card' | 'choice' | 'spelling';
  newWordsLearned: number;
  wordsMastered: number;
}

interface LocationState {
  result: SessionResult | null;
  results: [number, { wordId: number; isCorrect: boolean; quality: number; responseTime: number }][];
  totalWords?: number;
}

function calculateResultData(state: LocationState | null): LearningResultData {
  if (!state) {
    return {
      totalWords: 0,
      correctCount: 0,
      wrongCount: 0,
      accuracy: 0,
      totalTime: 0,
      mode: 'card',
      newWordsLearned: 0,
      wordsMastered: 0,
    };
  }

  const results = state.results || [];
  const correctCount = results.filter(([, r]) => r.isCorrect).length;
  const wrongCount = results.length - correctCount;
  const totalTime = results.reduce((sum, [, r]) => sum + r.responseTime, 0) / 1000;

  return {
    totalWords: state.totalWords || results.length,
    correctCount,
    wrongCount,
    accuracy: results.length > 0 ? Math.round((correctCount / results.length) * 100) : 0,
    totalTime: Math.round(totalTime),
    mode: (state.result?.mode as 'card' | 'choice' | 'spelling') || 'card',
    newWordsLearned: results.length,
    wordsMastered: correctCount,
  };
}

export default function LearnResult() {
  const navigate = useNavigate();
  const location = useLocation();
  const state = location.state as LocationState | null;

  const result = calculateResultData(state);

  const formatTime = (seconds: number) => {
    const mins = Math.floor(seconds / 60);
    const secs = Math.round(seconds % 60);
    return mins > 0 ? `${mins}分${secs}秒` : `${secs}秒`;
  };

  const getGrade = () => {
    if (result.accuracy >= 90) return { text: '优秀', emoji: '🌟', color: 'text-yellow-500' };
    if (result.accuracy >= 70) return { text: '良好', emoji: '👏', color: 'text-green-500' };
    if (result.accuracy >= 50) return { text: '及格', emoji: '💪', color: 'text-blue-500' };
    return { text: '继续加油', emoji: '📚', color: 'text-gray-500' };
  };

  const grade = getGrade();

  const getModeLabel = (mode: string) => {
    const labels: Record<string, string> = {
      card: '卡片模式',
      choice: '选择题',
      spelling: '拼写模式',
    };
    return labels[mode] || mode;
  };

  const handleRestart = () => {
    navigate('/learn');
  };

  const handleReviewWrong = () => {
    navigate('/learn', { state: { mode: 'review', onlyWrong: true } });
  };

  // 无数据时显示
  if (!state) {
    return (
      <div className="py-8">
        <Card className="max-w-2xl mx-auto">
          <div className="p-8 text-center">
            <div className="text-6xl mb-4">🤔</div>
            <h1 className="text-2xl font-bold text-gray-900 mb-2">没有学习记录</h1>
            <p className="text-gray-500 mb-6">请先完成一轮学习再来查看结果</p>
            <button
              onClick={() => navigate('/learn')}
              className="rounded-md bg-primary-600 px-6 py-2 text-sm font-medium text-white hover:bg-primary-700"
            >
              开始学习
            </button>
          </div>
        </Card>
      </div>
    );
  }

  return (
    <div className="py-8">
      <Card className="max-w-2xl mx-auto">
        <div className="p-8 text-center">
          {/* 成绩展示 */}
          <div className="text-6xl mb-4">{grade.emoji}</div>
          <h1 className="text-2xl font-bold text-gray-900 mb-2">学习完成！</h1>
          <p className={`text-lg font-medium ${grade.color}`}>{grade.text}</p>

          {/* 核心数据 */}
          <div className="mt-8 grid grid-cols-2 sm:grid-cols-4 gap-4">
            <div className="bg-gray-50 rounded-lg p-4">
              <div className="text-2xl font-bold text-gray-900">{result.totalWords}</div>
              <div className="text-sm text-gray-500">学习词汇</div>
            </div>
            <div className="bg-green-50 rounded-lg p-4">
              <div className="text-2xl font-bold text-green-600">{result.correctCount}</div>
              <div className="text-sm text-green-600">正确</div>
            </div>
            <div className="bg-red-50 rounded-lg p-4">
              <div className="text-2xl font-bold text-red-600">{result.wrongCount}</div>
              <div className="text-sm text-red-600">错误</div>
            </div>
            <div className="bg-primary-50 rounded-lg p-4">
              <div className="text-2xl font-bold text-primary-600">{result.accuracy}%</div>
              <div className="text-sm text-primary-600">正确率</div>
            </div>
          </div>

          {/* 详细统计 */}
          <div className="mt-8 bg-gray-50 rounded-lg p-4">
            <div className="grid grid-cols-2 gap-4 text-sm">
              <div className="flex justify-between">
                <span className="text-gray-500">学习模式</span>
                <span className="text-gray-900">{getModeLabel(result.mode)}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-gray-500">用时</span>
                <span className="text-gray-900">{formatTime(result.totalTime)}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-gray-500">新学单词</span>
                <span className="text-gray-900">{result.newWordsLearned}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-gray-500">已掌握</span>
                <span className="text-gray-900">{result.wordsMastered}</span>
              </div>
            </div>
          </div>

          {/* 正确率进度条 */}
          <div className="mt-6">
            <div className="flex justify-between text-sm text-gray-600 mb-1">
              <span>正确率</span>
              <span>{result.accuracy}%</span>
            </div>
            <div className="h-3 bg-gray-200 rounded-full overflow-hidden">
              <div
                className={`h-full rounded-full transition-all ${
                  result.accuracy >= 70
                    ? 'bg-green-500'
                    : result.accuracy >= 50
                    ? 'bg-yellow-500'
                    : 'bg-red-500'
                }`}
                style={{ width: `${result.accuracy}%` }}
              />
            </div>
          </div>

          {/* 操作按钮 */}
          <div className="mt-8 space-y-3">
            <Button variant="primary" className="w-full" onClick={handleRestart}>
              继续学习
            </Button>

            {result.wrongCount > 0 && (
              <Button variant="outline" className="w-full" onClick={handleReviewWrong}>
                复习错词 ({result.wrongCount}个)
              </Button>
            )}

            <button
              onClick={() => navigate('/vocabulary')}
              className="block w-full text-center py-2 text-sm text-gray-600 hover:text-gray-900"
            >
              返回词库
            </button>
          </div>
        </div>
      </Card>

      {/* 学习建议 */}
      <div className="max-w-2xl mx-auto mt-6">
        <Card>
          <div className="p-4">
            <h3 className="font-medium text-gray-900 mb-2">💡 学习建议</h3>
            {result.accuracy >= 80 ? (
              <p className="text-gray-600 text-sm">
                表现很棒！建议尝试更高难度的学习模式，如拼写模式，进一步巩固记忆。
              </p>
            ) : result.accuracy >= 60 ? (
              <p className="text-gray-600 text-sm">
                掌握情况不错！建议今天再复习一次错词，加深印象。
              </p>
            ) : (
              <p className="text-gray-600 text-sm">
                这些单词还需要加强练习。建议使用卡片模式反复学习，熟悉后再尝试其他模式。
              </p>
            )}
          </div>
        </Card>
      </div>
    </div>
  );
}