import { useState, useCallback } from 'react';
import { Button, Card, Badge } from '@abandon/ui';
import type { Word } from '@/api/modules/words';

export interface ChoiceModeProps {
  word: Word;
  options: string[];
  correctIndex: number;
  onAnswer: (isCorrect: boolean, selectedIndex: number) => void;
}

export function ChoiceMode({
  word,
  options,
  correctIndex,
  onAnswer,
}: ChoiceModeProps) {
  const [selectedIndex, setSelectedIndex] = useState<number | null>(null);
  const [answered, setAnswered] = useState(false);

  const isCorrect = selectedIndex === correctIndex;

  const handleSelect = useCallback((index: number) => {
    if (answered) return;
    setSelectedIndex(index);
  }, [answered]);

  const handleConfirm = useCallback(() => {
    if (selectedIndex === null || answered) return;
    setAnswered(true);
    onAnswer(isCorrect, selectedIndex);
  }, [selectedIndex, answered, isCorrect, onAnswer]);

  const getOptionStyle = (index: number) => {
    if (!answered) {
      return selectedIndex === index
        ? 'border-primary-500 bg-primary-50'
        : 'border-gray-200 hover:border-gray-300 hover:bg-gray-50';
    }

    if (index === correctIndex) {
      return 'border-green-500 bg-green-50';
    }

    if (index === selectedIndex && !isCorrect) {
      return 'border-red-500 bg-red-50';
    }

    return 'border-gray-200 bg-gray-50';
  };

  const getOptionLabel = (index: number) => {
    if (!answered) return null;
    if (index === correctIndex) {
      return <span className="text-green-600 text-sm">✓ 正确答案</span>;
    }
    if (index === selectedIndex && !isCorrect) {
      return <span className="text-red-600 text-sm">✗ 你的选择</span>;
    }
    return null;
  };

  return (
    <Card className="max-w-2xl mx-auto">
      <div className="p-8">
        {/* 题目 */}
        <div className="text-center mb-8">
          <Badge variant="default" size="sm" className="mb-4">
            选择题
          </Badge>
          <h2 className="text-lg text-gray-500 mb-2">请选择正确的中文释义</h2>
          <h1 className="text-3xl font-bold text-gray-900">{word.word}</h1>
          {word.phonetic_us && (
            <p className="mt-2 text-gray-500">/{word.phonetic_us}/</p>
          )}
        </div>

        {/* 选项 */}
        <div className="space-y-3">
          {options.map((option, index) => (
            <button
              key={index}
              onClick={() => handleSelect(index)}
              disabled={answered}
              className={`w-full text-left p-4 rounded-lg border-2 transition-all ${getOptionStyle(index)} ${
                answered ? 'cursor-default' : 'cursor-pointer'
              }`}
            >
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-3">
                  <span className="flex items-center justify-center w-8 h-8 rounded-full border border-gray-300 text-sm font-medium">
                    {String.fromCharCode(65 + index)}
                  </span>
                  <span className="text-gray-900">{option}</span>
                </div>
                {getOptionLabel(index)}
              </div>
            </button>
          ))}
        </div>

        {/* 确认按钮 */}
        {!answered && (
          <div className="mt-8 flex justify-center">
            <Button
              size="lg"
              onClick={handleConfirm}
              disabled={selectedIndex === null}
            >
              确认答案
            </Button>
          </div>
        )}

        {/* 答案解析 */}
        {answered && (
          <div className="mt-8 p-4 rounded-lg bg-gray-50">
            <h3 className="font-medium text-gray-900 mb-2">
              {isCorrect ? '🎉 回答正确！' : '📝 答案解析'}
            </h3>
            {word.definitions[0] && (
              <div>
                <p className="text-gray-700">
                  <span className="font-medium">{word.word}</span> 的释义：
                </p>
                <p className="text-gray-600 mt-1">
                  {word.definitions[0].definition_cn || word.definitions[0].definition}
                </p>
                {word.definitions[0].example && (
                  <p className="text-gray-500 text-sm mt-2 italic">
                    例：{word.definitions[0].example}
                  </p>
                )}
              </div>
            )}
          </div>
        )}
      </div>
    </Card>
  );
}

export default ChoiceMode;