import { useState, useCallback, useEffect } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { Button, Card, Badge } from '@abandon/ui';
import {
  getTodayWords,
  submitReview,
  getChoiceQuestion,
  submitChoiceAnswer,
  getSpellingQuestion,
  submitSpellingAnswer,
  startSession,
  completeSession,
  type UserWord,
  type TodayWords,
  type ChoiceQuestion,
  type SpellingQuestion,
} from '@/api/modules/learning';
import { getWord, type Word } from '@/api/modules/words';
import { ModeSelector, type LearningMode } from '@/components/learning/ModeSelector';
import { ChoiceMode } from '@/components/learning/ChoiceMode';
import { SpellingMode } from '@/components/learning/SpellingMode';

// 学习记录类型
interface LearningResult {
  wordId: number;
  isCorrect: boolean;
  quality: number;
  responseTime: number;
}

// 选择题状态
interface ChoiceState {
  question: ChoiceQuestion | null;
  selectedIndex: number | null;
  answered: boolean;
}

// 拼写题状态
interface SpellingState {
  question: SpellingQuestion | null;
  answered: boolean;
}

export default function Learn() {
  const navigate = useNavigate();

  // 基础状态
  const [mode, setMode] = useState<LearningMode>('card');
  const [currentIndex, setCurrentIndex] = useState(0);
  const [showAnswer, setShowAnswer] = useState(false);
  const [results, setResults] = useState<Map<number, LearningResult>>(new Map());
  const [startTime, setStartTime] = useState<number>(Date.now());
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  // 会话状态
  const [sessionId, setSessionId] = useState<string | null>(null);

  // 真实数据状态
  const [todayWords, setTodayWords] = useState<TodayWords | null>(null);
  const [wordDetails, setWordDetails] = useState<Map<number, Word>>(new Map());

  // 选择题状态
  const [choiceState, setChoiceState] = useState<ChoiceState>({
    question: null,
    selectedIndex: null,
    answered: false,
  });

  // 拼写题状态
  const [spellingState, setSpellingState] = useState<SpellingState>({
    question: null,
    answered: false,
  });

  // 获取当前学习词汇
  const allWords: UserWord[] = todayWords ? [...todayWords.new_words, ...todayWords.review_words] : [];
  const currentWord = allWords[currentIndex];
  const wordDetail = currentWord ? wordDetails.get(currentWord.word_id) : null;

  // 加载今日学习词汇
  useEffect(() => {
    async function loadTodayWords() {
      try {
        setIsLoading(true);
        const data = await getTodayWords({ new_limit: 10, review_limit: 20 });
        setTodayWords(data);

        // 预加载词汇详情
        const allWords = [...data.new_words, ...data.review_words];
        const details = new Map<number, Word>();

        await Promise.all(
          allWords.map(async (userWord) => {
            try {
              const word = await getWord(userWord.word_id);
              details.set(userWord.word_id, word);
            } catch (e) {
              console.error(`Failed to load word ${userWord.word_id}:`, e);
            }
          })
        );

        setWordDetails(details);
        setError(null);

        // 开始学习会话
        try {
          const session = await startSession({
            mode: mode,
            new_limit: 10,
            review_limit: 20,
          });
          setSessionId(session.session_id);
        } catch (e) {
          console.error('Failed to start session:', e);
        }
      } catch (e) {
        console.error('Failed to load today words:', e);
        setError('加载学习数据失败，请稍后重试');
      } finally {
        setIsLoading(false);
      }
    }

    loadTodayWords();
  }, []);

  // 切换模式时重置状态
  useEffect(() => {
    setShowAnswer(false);
    setChoiceState({ question: null, selectedIndex: null, answered: false });
    setSpellingState({ question: null, answered: false });
    setStartTime(Date.now());
  }, [mode]);

  // 加载选择题题目
  useEffect(() => {
    if (mode === 'choice' && currentWord && !choiceState.question) {
      loadChoiceQuestion(currentWord.word_id);
    }
  }, [mode, currentWord, choiceState.question]);

  // 加载拼写题题目
  useEffect(() => {
    if (mode === 'spelling' && currentWord && !spellingState.question) {
      loadSpellingQuestion(currentWord.word_id);
    }
  }, [mode, currentWord, spellingState.question]);

  const loadChoiceQuestion = async (wordId: number) => {
    try {
      const question = await getChoiceQuestion(wordId);
      setChoiceState({ question, selectedIndex: null, answered: false });
    } catch (e) {
      console.error('Failed to load choice question:', e);
    }
  };

  const loadSpellingQuestion = async (wordId: number) => {
    try {
      const question = await getSpellingQuestion(wordId, true);
      setSpellingState({ question, answered: false });
    } catch (e) {
      console.error('Failed to load spelling question:', e);
    }
  };

  // 提交卡片模式结果
  const submitCardResult = useCallback(async (wordId: number, isCorrect: boolean, quality: number) => {
    const responseTime = Date.now() - startTime;

    setResults((prev) => {
      const newResults = new Map(prev);
      newResults.set(wordId, { wordId, isCorrect, quality, responseTime });
      return newResults;
    });

    setIsSubmitting(true);
    try {
      await submitReview({
        word_id: wordId,
        is_correct: isCorrect,
        quality: quality,
        response_time: responseTime,
        mode: 'card',
      });
    } catch (error) {
      console.error('提交失败:', error);
    } finally {
      setIsSubmitting(false);
    }
  }, [startTime]);

  // 提交选择题结果
  const handleChoiceAnswer = useCallback(async (isCorrect: boolean, selectedIndex: number) => {
    if (!currentWord || !choiceState.question) return;

    const responseTime = Date.now() - startTime;
    const quality = isCorrect ? (responseTime < 3000 ? 5 : responseTime < 5000 ? 4 : 3) : 2;

    setResults((prev) => {
      const newResults = new Map(prev);
      newResults.set(currentWord.word_id, {
        wordId: currentWord.word_id,
        isCorrect,
        quality,
        responseTime,
      });
      return newResults;
    });

    setChoiceState((prev) => ({ ...prev, answered: true }));

    setIsSubmitting(true);
    try {
      await submitChoiceAnswer({
        word_id: currentWord.word_id,
        selected_option_id: choiceState.question!.options[selectedIndex].id,
        response_time: responseTime,
      });
    } catch (error) {
      console.error('提交失败:', error);
    } finally {
      setIsSubmitting(false);
    }
  }, [currentWord, choiceState.question, startTime]);

  // 提交拼写结果
  const handleSpellingAnswer = useCallback(async (isCorrect: boolean, userInput: string) => {
    if (!currentWord) return;

    const responseTime = Date.now() - startTime;
    const quality = isCorrect ? (responseTime < 5000 ? 5 : responseTime < 10000 ? 4 : 3) : 2;

    setResults((prev) => {
      const newResults = new Map(prev);
      newResults.set(currentWord.word_id, {
        wordId: currentWord.word_id,
        isCorrect,
        quality,
        responseTime,
      });
      return newResults;
    });

    setSpellingState((prev) => ({ ...prev, answered: true }));

    setIsSubmitting(true);
    try {
      await submitSpellingAnswer({
        word_id: currentWord.word_id,
        user_input: userInput,
        response_time: responseTime,
      });
    } catch (error) {
      console.error('提交失败:', error);
    } finally {
      setIsSubmitting(false);
    }
  }, [currentWord, startTime]);

  // 跳转到下一个单词
  const goToNext = useCallback(() => {
    if (currentIndex < allWords.length - 1) {
      setCurrentIndex((prev) => prev + 1);
      setShowAnswer(false);
      setChoiceState({ question: null, selectedIndex: null, answered: false });
      setSpellingState({ question: null, answered: false });
      setStartTime(Date.now());
    } else {
      // 学习完成
      finishLearning();
    }
  }, [currentIndex, allWords.length]);

  // 完成学习
  const finishLearning = useCallback(async () => {
    if (sessionId) {
      try {
        const result = await completeSession(sessionId);
        navigate('/learn/result', { state: { result, results: Array.from(results.entries()) } });
      } catch (e) {
        console.error('Failed to complete session:', e);
        // 即使失败也跳转到结果页
        navigate('/learn/result', {
          state: {
            result: null,
            results: Array.from(results.entries()),
            totalWords: allWords.length,
          },
        });
      }
    } else {
      navigate('/learn/result', {
        state: {
          result: null,
          results: Array.from(results.entries()),
          totalWords: allWords.length,
        },
      });
    }
  }, [sessionId, results, navigate, allWords.length]);

  // 卡片模式评分处理
  const handleQualityAnswer = useCallback((quality: number) => {
    if (!currentWord) return;
    const isCorrect = quality >= 3;
    submitCardResult(currentWord.word_id, isCorrect, quality);
    setShowAnswer(false);
    setStartTime(Date.now());
    goToNext();
  }, [currentWord, submitCardResult, goToNext]);

  const handleAnswer = useCallback((isCorrect: boolean) => {
    handleQualityAnswer(isCorrect ? 4 : 1);
  }, [handleQualityAnswer]);

  // 计算学习统计
  const learnedCount = results.size;
  const correctCount = Array.from(results.values()).filter((r) => r.isCorrect).length;
  const accuracy = learnedCount > 0 ? Math.round((correctCount / learnedCount) * 100) : 0;

  // 加载中状态
  if (isLoading) {
    return (
      <div className="flex min-h-[60vh] flex-col items-center justify-center">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600"></div>
        <p className="mt-4 text-gray-600">加载学习中...</p>
      </div>
    );
  }

  // 错误状态
  if (error) {
    return (
      <div className="flex min-h-[60vh] flex-col items-center justify-center">
        <div className="text-center">
          <div className="text-6xl mb-4">😕</div>
          <h1 className="text-2xl font-bold text-gray-900">{error}</h1>
          <button
            onClick={() => window.location.reload()}
            className="mt-6 rounded-md bg-primary-600 px-6 py-2 text-sm font-medium text-white hover:bg-primary-700"
          >
            重新加载
          </button>
        </div>
      </div>
    );
  }

  // 无学习任务
  if (allWords.length === 0) {
    return (
      <div className="flex min-h-[60vh] flex-col items-center justify-center">
        <div className="text-center">
          <h1 className="text-2xl font-bold text-gray-900">暂无学习任务</h1>
          <p className="mt-2 text-gray-600">请先选择一个词书开始学习</p>
          <Link
            to="/vocabulary"
            className="mt-6 inline-block rounded-md bg-primary-600 px-6 py-2 text-sm font-medium text-white hover:bg-primary-700"
          >
            浏览词库
          </Link>
        </div>
      </div>
    );
  }

  return (
    <div className="py-8">
      {/* 模式选择器 */}
      <ModeSelector currentMode={mode} onModeChange={setMode} />

      {/* 进度条 */}
      <div className="mb-6">
        <div className="flex items-center justify-between text-sm text-gray-600">
          <span>
            {currentIndex + 1} / {allWords.length}
          </span>
          <span>
            新词 {todayWords?.total_new || 0} / 复习 {todayWords?.total_review || 0}
          </span>
        </div>
        <div className="mt-2 h-2 bg-gray-200 rounded-full overflow-hidden">
          <div
            className="h-full bg-primary-500 rounded-full transition-all"
            style={{ width: `${((currentIndex + 1) / allWords.length) * 100}%` }}
          />
        </div>
        {learnedCount > 0 && (
          <div className="mt-2 text-sm text-gray-500">
            已学 {learnedCount} 词，正确率 {accuracy}%
          </div>
        )}
      </div>

      {/* 卡片模式 */}
      {mode === 'card' && wordDetail && (
        <Card className="max-w-2xl mx-auto">
          <div className="p-8 text-center">
            <div className="mb-4">
              {currentWord.status === 0 && <Badge variant="default">生词</Badge>}
              {currentWord.status === 1 && <Badge variant="warning">学习中</Badge>}
              {currentWord.status === 2 && <Badge variant="success">已掌握</Badge>}
            </div>

            <h1 className="text-4xl font-bold text-gray-900">{currentWord.word}</h1>
            {wordDetail.phonetic_us && (
              <p className="mt-2 text-lg text-gray-500">/{wordDetail.phonetic_us}/</p>
            )}

            {!showAnswer && (
              <Button
                className="mt-8"
                size="lg"
                onClick={() => setShowAnswer(true)}
              >
                显示答案
              </Button>
            )}

            {showAnswer && (
              <div className="mt-8 text-left">
                {wordDetail.definitions.map((def, index) => (
                  <div key={def.id} className={index > 0 ? 'mt-4 pt-4 border-t border-gray-100' : ''}>
                    <div className="flex items-center gap-2">
                      {def.pos && <Badge variant="default" size="sm">{def.pos}</Badge>}
                      <span className="text-gray-900">{def.definition}</span>
                    </div>
                    {def.definition_cn && (
                      <p className="mt-1 text-gray-600">{def.definition_cn}</p>
                    )}
                    {def.example && (
                      <p className="mt-2 text-sm text-gray-500 italic">{def.example}</p>
                    )}
                  </div>
                ))}
              </div>
            )}
          </div>

          {showAnswer && (
            <div className="border-t border-gray-200 p-4">
              <div className="mb-4">
                <p className="text-sm text-gray-500 text-center mb-2">记忆程度评分</p>
                <div className="flex gap-2 justify-center">
                  {[0, 1, 2, 3, 4, 5].map((q) => (
                    <button
                      key={q}
                      onClick={() => handleQualityAnswer(q)}
                      disabled={isSubmitting}
                      className={`w-10 h-10 rounded-full text-sm font-medium transition-colors ${
                        q <= 1
                          ? 'bg-red-100 text-red-700 hover:bg-red-200'
                          : q === 2
                          ? 'bg-yellow-100 text-yellow-700 hover:bg-yellow-200'
                          : 'bg-green-100 text-green-700 hover:bg-green-200'
                      }`}
                    >
                      {q}
                    </button>
                  ))}
                </div>
              </div>

              <div className="flex gap-4">
                <Button
                  variant="danger"
                  className="flex-1"
                  onClick={() => handleAnswer(false)}
                  disabled={isSubmitting}
                >
                  不认识
                </Button>
                <Button
                  variant="primary"
                  className="flex-1 bg-green-600 hover:bg-green-700"
                  onClick={() => handleAnswer(true)}
                  disabled={isSubmitting}
                >
                  认识
                </Button>
              </div>
            </div>
          )}
        </Card>
      )}

      {/* 选择题模式 */}
      {mode === 'choice' && wordDetail && choiceState.question && (
        <div>
          <ChoiceMode
            word={wordDetail}
            options={choiceState.question.options.map(o => o.text)}
            correctIndex={choiceState.question.options.findIndex(o => o.is_correct)}
            onAnswer={handleChoiceAnswer}
          />
          {choiceState.answered && (
            <div className="max-w-2xl mx-auto mt-4">
              <Button variant="primary" className="w-full" onClick={goToNext}>
                下一题
              </Button>
            </div>
          )}
        </div>
      )}

      {/* 拼写模式 */}
      {mode === 'spelling' && wordDetail && spellingState.question && (
        <div>
          <SpellingMode
            word={wordDetail}
            onAnswer={handleSpellingAnswer}
            showHint={true}
          />
          {spellingState.answered && (
            <div className="max-w-2xl mx-auto mt-4">
              <Button variant="primary" className="w-full" onClick={goToNext}>
                下一题
              </Button>
            </div>
          )}
        </div>
      )}

      {/* 完成按钮 */}
      {learnedCount > 0 && (
        <div className="max-w-2xl mx-auto mt-6 text-center">
          <Button variant="outline" onClick={finishLearning}>
            结束学习
          </Button>
        </div>
      )}
    </div>
  );
}