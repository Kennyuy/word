import { View, Text, StyleSheet, TextInput, TouchableOpacity, Keyboard } from 'react-native';
import React, { useState, useEffect, useRef } from 'react';
import type { LearningWord } from '@abandon/types';

interface SpellingModeProps {
  word: LearningWord;
  onResult: (isCorrect: boolean) => void;
  onNext: () => void;
}

export function SpellingMode({ word, onResult, onNext }: SpellingModeProps) {
  const [input, setInput] = useState('');
  const [showHint, setShowHint] = useState(false);
  const [attempts, setAttempts] = useState(0);
  const [isCorrect, setIsCorrect] = useState<boolean | null>(null);
  const inputRef = useRef<TextInput>(null);

  useEffect(() => {
    setInput('');
    setShowHint(false);
    setAttempts(0);
    setIsCorrect(null);
    setTimeout(() => inputRef.current?.focus(), 100);
  }, [word]);

  const checkAnswer = () => {
    const correct = input.trim().toLowerCase() === word.word.toLowerCase();

    if (correct) {
      setIsCorrect(true);
      Keyboard.dismiss();
      setTimeout(() => {
        onResult(true);
        onNext();
      }, 1500);
    } else {
      setAttempts(attempts + 1);
      if (attempts >= 2) {
        // 3次错误后显示答案
        setIsCorrect(false);
        Keyboard.dismiss();
        setTimeout(() => {
          onResult(false);
          onNext();
        }, 2000);
      }
    }
  };

  const getHint = () => {
    // 显示单词的部分字母
    const hint = word.word.split('').map((char, index) => {
      if (index === 0 || index === word.word.length - 1) {
        return char;
      }
      if (Math.random() > 0.5) {
        return char;
      }
      return '_';
    }).join('');
    return hint;
  };

  return (
    <View style={styles.container}>
      {/* 提示信息 */}
      <View style={styles.hintCard}>
        <Text style={styles.label}>请拼写以下释义对应的单词</Text>
        <Text style={styles.meaning}>{word.meaning}</Text>
        {word.phonetic && (
          <Text style={styles.phonetic}>/{word.phonetic}/</Text>
        )}
      </View>

      {/* 输入区域 */}
      <View style={styles.inputContainer}>
        <TextInput
          ref={inputRef}
          style={[
            styles.input,
            isCorrect === true && styles.correctInput,
            isCorrect === false && styles.wrongInput,
          ]}
          value={input}
          onChangeText={setInput}
          placeholder="输入单词..."
          placeholderTextColor="#94a3b8"
          autoCapitalize="none"
          autoCorrect={false}
          editable={isCorrect === null}
          onSubmitEditing={checkAnswer}
        />

        {/* 尝试次数 */}
        {attempts > 0 && isCorrect === null && (
          <Text style={styles.attempts}>已尝试 {attempts} 次（共3次）</Text>
        )}
      </View>

      {/* 提示按钮 */}
      {isCorrect === null && (
        <TouchableOpacity
          style={styles.hintButton}
          onPress={() => setShowHint(true)}
        >
          <Text style={styles.hintButtonText}>
            {showHint ? getHint() : '需要提示？'}
          </Text>
        </TouchableOpacity>
      )}

      {/* 提交按钮 */}
      {isCorrect === null && (
        <TouchableOpacity
          style={[styles.submitButton, !input.trim() && styles.disabledButton]}
          onPress={checkAnswer}
          disabled={!input.trim()}
        >
          <Text style={styles.submitButtonText}>确认</Text>
        </TouchableOpacity>
      )}

      {/* 结果反馈 */}
      {isCorrect !== null && (
        <View
          style={[
            styles.feedback,
            isCorrect ? styles.correctFeedback : styles.wrongFeedback,
          ]}
        >
          <Text style={styles.feedbackText}>
            {isCorrect ? '✓ 正确!' : '✗ 错误'}
          </Text>
          <Text style={styles.correctAnswer}>
            正确拼写: {word.word}
          </Text>
        </View>
      )}
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    padding: 20,
  },
  hintCard: {
    backgroundColor: '#f8fafc',
    padding: 24,
    borderRadius: 16,
    alignItems: 'center',
    marginBottom: 32,
  },
  label: {
    fontSize: 14,
    color: '#64748b',
    marginBottom: 12,
  },
  meaning: {
    fontSize: 20,
    fontWeight: '600',
    color: '#1e293b',
    textAlign: 'center',
  },
  phonetic: {
    fontSize: 14,
    color: '#64748b',
    marginTop: 8,
  },
  inputContainer: {
    marginBottom: 20,
  },
  input: {
    height: 56,
    borderWidth: 2,
    borderColor: '#e2e8f0',
    borderRadius: 12,
    paddingHorizontal: 20,
    fontSize: 20,
    textAlign: 'center',
    backgroundColor: '#fff',
  },
  correctInput: {
    borderColor: '#22c55e',
    backgroundColor: '#f0fdf4',
  },
  wrongInput: {
    borderColor: '#ef4444',
    backgroundColor: '#fef2f2',
  },
  attempts: {
    textAlign: 'center',
    color: '#f59e0b',
    marginTop: 8,
    fontSize: 14,
  },
  hintButton: {
    alignItems: 'center',
    padding: 12,
    marginBottom: 20,
  },
  hintButtonText: {
    fontSize: 16,
    color: '#6366f1',
  },
  submitButton: {
    backgroundColor: '#6366f1',
    paddingVertical: 16,
    borderRadius: 12,
    alignItems: 'center',
  },
  disabledButton: {
    backgroundColor: '#cbd5e1',
  },
  submitButtonText: {
    color: '#fff',
    fontSize: 18,
    fontWeight: '600',
  },
  feedback: {
    marginTop: 20,
    padding: 20,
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
    fontSize: 20,
    fontWeight: '600',
    marginBottom: 8,
  },
  correctAnswer: {
    fontSize: 16,
    color: '#64748b',
  },
});