import { useState, useCallback, useRef, useEffect } from 'react';
import { Button, Card, Badge } from '@abandon/ui';
import type { Word } from '@/api/modules/words';

export interface SpellingModeProps {
  word: Word;
  onAnswer: (isCorrect: boolean, userInput: string) => void;
  showHint?: boolean;
}

export function SpellingMode({ word, onAnswer, showHint = false }: SpellingModeProps) {
  const [userInput, setUserInput] = useState('');
  const [answered, setAnswered] = useState(false);
  const [showWordHint, setShowWordHint] = useState(false);
  const [hintLevel, setHintLevel] = useState(0);
  const inputRef = useRef<HTMLInputElement>(null);

  const isCorrect = userInput.toLowerCase().trim() === word.word.toLowerCase();

  // 自动聚焦输入框
  useEffect(() => {
    inputRef.current?.focus();
  }, []);

  // 提示功能：显示部分字母
  const getHint = useCallback(() => {
    if (hintLevel === 0) {
      // 首字母提示
      return word.word[0] + '_'.repeat(word.word.length - 1);
    } else if (hintLevel === 1) {
      // 首尾字母提示
      return word.word[0] + '_'.repeat(word.word.length - 2) + word.word[word.word.length - 1];
    } else {
      // 显示完整单词
      return word.word;
    }
  }, [word.word, hintLevel]);

  const handleSubmit = useCallback(
    (e: React.FormEvent) => {
      e.preventDefault();
      if (!userInput.trim() || answered) return;
      setAnswered(true);
      onAnswer(isCorrect, userInput.trim());
    },
    [userInput, answered, isCorrect, onAnswer]
  );

  const handleShowHint = useCallback(() => {
    setHintLevel((prev) => Math.min(prev + 1, 2));
    setShowWordHint(true);
  }, []);

  const handleRetry = useCallback(() => {
    setUserInput('');
    setAnswered(false);
    setShowWordHint(false);
    setHintLevel(0);
    inputRef.current?.focus();
  }, []);

  return (
    <Card className="max-w-2xl mx-auto">
      <div className="p-8">
        {/* 题目 */}
        <div className="text-center mb-8">
          <Badge variant="default" size="sm" className="mb-4">
            拼写模式
          </Badge>
          <h2 className="text-lg text-gray-500 mb-2">请根据释义拼写单词</h2>
        </div>

        {/* 释义区域 */}
        <div className="bg-gray-50 rounded-lg p-6 mb-6">
          {word.definitions.map((def, index) => (
            <div key={def.id} className={index > 0 ? 'mt-4 pt-4 border-t border-gray-200' : ''}>
              <div className="flex items-center gap-2 mb-2">
                <Badge variant="default" size="sm">
                  {def.pos}
                </Badge>
              </div>
              <p className="text-lg text-gray-900">{def.definition_cn || def.definition}</p>
              {def.example && (
                <p className="text-gray-500 text-sm mt-2 italic">{def.example}</p>
              )}
            </div>
          ))}
        </div>

        {/* 提示区域 */}
        {(showHint || showWordHint) && (
          <div className="mb-6 p-4 bg-yellow-50 rounded-lg border border-yellow-200">
            <div className="flex items-center justify-between">
              <span className="text-yellow-700 text-sm">💡 提示：</span>
              <span className="text-yellow-800 font-mono text-lg">{getHint()}</span>
            </div>
          </div>
        )}

        {/* 输入区域 */}
        {!answered ? (
          <form onSubmit={handleSubmit}>
            <div className="mb-4">
              <input
                ref={inputRef}
                type="text"
                value={userInput}
                onChange={(e) => setUserInput(e.target.value)}
                placeholder="请输入单词..."
                className="w-full px-4 py-3 text-lg border-2 border-gray-200 rounded-lg focus:border-primary-500 focus:outline-none"
                autoComplete="off"
                autoCorrect="off"
                autoCapitalize="off"
                spellCheck={false}
              />
            </div>

            <div className="flex gap-4">
              {showHint && hintLevel < 2 && (
                <Button variant="outline" onClick={handleShowHint} type="button">
                  获取提示
                </Button>
              )}
              <Button
                variant="primary"
                className="flex-1"
                type="submit"
                disabled={!userInput.trim()}
              >
                提交答案
              </Button>
            </div>
          </form>
        ) : (
          <div className="space-y-6">
            {/* 结果显示 */}
            <div
              className={`p-6 rounded-lg ${
                isCorrect ? 'bg-green-50 border border-green-200' : 'bg-red-50 border border-red-200'
              }`}
            >
              <div className="text-center">
                <div className="text-4xl mb-2">{isCorrect ? '🎉' : '😅'}</div>
                <h3 className={`text-lg font-medium ${isCorrect ? 'text-green-700' : 'text-red-700'}`}>
                  {isCorrect ? '拼写正确！' : '拼写错误'}
                </h3>
              </div>

              {!isCorrect && (
                <div className="mt-4">
                  <p className="text-gray-600 text-center">
                    正确答案：<span className="font-bold text-gray-900">{word.word}</span>
                  </p>
                  <p className="text-gray-500 text-center text-sm mt-1">
                    你的答案：<span className="font-medium">{userInput}</span>
                  </p>
                </div>
              )}
            </div>

            {/* 详细释义 */}
            <div className="bg-gray-50 rounded-lg p-4">
              <h4 className="font-medium text-gray-900 mb-2">
                {word.word}
                {word.phonetic_us && <span className="text-gray-500 text-sm ml-2">/{word.phonetic_us}/</span>}
              </h4>
              {word.definitions[0] && (
                <p className="text-gray-600">{word.definitions[0].definition}</p>
              )}
            </div>

            {/* 重试按钮 */}
            {!isCorrect && (
              <Button variant="outline" className="w-full" onClick={handleRetry}>
                再试一次
              </Button>
            )}
          </div>
        )}
      </div>
    </Card>
  );
}

export default SpellingMode;