import { View, Text, StyleSheet, TouchableOpacity, Animated } from 'react-native';
import React, { useState, useEffect } from 'react';
import type { LearningWord } from '@abandon/types';

interface ChoiceModeProps {
  word: LearningWord;
  options: string[];
  onResult: (isCorrect: boolean) => void;
  onNext: () => void;
}

export function ChoiceMode({ word, options, onResult, onNext }: ChoiceModeProps) {
  const [selected, setSelected] = useState<string | null>(null);
  const [isCorrect, setIsCorrect] = useState<boolean | null>(null);
  const [scaleAnim] = useState(new Animated.Value(1));

  useEffect(() => {
    setSelected(null);
    setIsCorrect(null);
  }, [word]);

  const handleSelect = (option: string) => {
    if (selected) return; // 已选择，不可再选

    const correct = option.toLowerCase() === word.meaning.toLowerCase();
    setSelected(option);
    setIsCorrect(correct);

    // 动画效果
    Animated.sequence([
      Animated.timing(scaleAnim, {
        toValue: 1.05,
        duration: 100,
        useNativeDriver: true,
      }),
      Animated.timing(scaleAnim, {
        toValue: 1,
        duration: 100,
        useNativeDriver: true,
      }),
    ]).start();

    // 延迟后自动下一个
    setTimeout(() => {
      onResult(correct);
      onNext();
    }, 1500);
  };

  const getOptionStyle = (option: string) => {
    if (!selected) return styles.option;
    if (option.toLowerCase() === word.meaning.toLowerCase()) {
      return [styles.option, styles.correctOption];
    }
    if (option === selected && !isCorrect) {
      return [styles.option, styles.wrongOption];
    }
    return [styles.option, styles.disabledOption];
  };

  const getOptionTextStyle = (option: string) => {
    if (!selected) return styles.optionText;
    if (option.toLowerCase() === word.meaning.toLowerCase()) {
      return [styles.optionText, styles.correctText];
    }
    if (option === selected && !isCorrect) {
      return [styles.optionText, styles.wrongText];
    }
    return [styles.optionText, styles.disabledText];
  };

  return (
    <View style={styles.container}>
      {/* 单词展示 */}
      <View style={styles.wordCard}>
        <Text style={styles.word}>{word.word}</Text>
        {word.phonetic && <Text style={styles.phonetic}>/{word.phonetic}/</Text>}
      </View>

      {/* 选项列表 */}
      <View style={styles.optionsContainer}>
        {options.map((option, index) => (
          <TouchableOpacity
            key={index}
            style={getOptionStyle(option)}
            onPress={() => handleSelect(option)}
            disabled={!!selected}
            activeOpacity={0.8}
          >
            <View style={styles.optionLabel}>
              <Text style={styles.optionLabelText}>
                {String.fromCharCode(65 + index)}
              </Text>
            </View>
            <Text style={getOptionTextStyle(option)}>{option}</Text>
          </TouchableOpacity>
        ))}
      </View>

      {/* 结果反馈 */}
      {selected && (
        <Animated.View
          style={[
            styles.feedback,
            isCorrect ? styles.correctFeedback : styles.wrongFeedback,
            { transform: [{ scale: scaleAnim }] },
          ]}
        >
          <Text style={styles.feedbackText}>
            {isCorrect ? '✓ 正确!' : '✗ 错误'}
          </Text>
          {!isCorrect && (
            <Text style={styles.correctAnswer}>
              正确答案: {word.meaning}
            </Text>
          )}
        </Animated.View>
      )}
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    padding: 20,
  },
  wordCard: {
    alignItems: 'center',
    paddingVertical: 40,
  },
  word: {
    fontSize: 36,
    fontWeight: 'bold',
    color: '#1e293b',
  },
  phonetic: {
    fontSize: 16,
    color: '#64748b',
    marginTop: 8,
  },
  optionsContainer: {
    marginTop: 20,
  },
  option: {
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: '#fff',
    padding: 16,
    borderRadius: 12,
    marginBottom: 12,
    borderWidth: 2,
    borderColor: '#e2e8f0',
  },
  correctOption: {
    backgroundColor: '#dcfce7',
    borderColor: '#22c55e',
  },
  wrongOption: {
    backgroundColor: '#fee2e2',
    borderColor: '#ef4444',
  },
  disabledOption: {
    backgroundColor: '#f8fafc',
    borderColor: '#e2e8f0',
    opacity: 0.5,
  },
  optionLabel: {
    width: 28,
    height: 28,
    borderRadius: 14,
    backgroundColor: '#6366f1',
    justifyContent: 'center',
    alignItems: 'center',
    marginRight: 12,
  },
  optionLabelText: {
    color: '#fff',
    fontWeight: '600',
    fontSize: 14,
  },
  optionText: {
    fontSize: 16,
    color: '#1e293b',
    flex: 1,
  },
  correctText: {
    color: '#166534',
    fontWeight: '600',
  },
  wrongText: {
    color: '#991b1b',
  },
  disabledText: {
    color: '#94a3b8',
  },
  feedback: {
    marginTop: 20,
    padding: 16,
    borderRadius: 12,
    alignItems: 'center',
  },
  correctFeedback: {
    backgroundColor: '#dcfce7',
  },
  wrongFeedback: {
    backgroundColor: '#fee2e2',
  },
  feedbackText: {
    fontSize: 18,
    fontWeight: '600',
  },
  correctAnswer: {
    fontSize: 14,
    color: '#64748b',
    marginTop: 8,
  },
});