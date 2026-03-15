import { View, Text, TouchableOpacity, StyleSheet, Animated } from 'react-native';
import React, { useRef, useState } from 'react';
import type { LearningWord } from '@abandon/types';

interface WordCardProps {
  word: LearningWord;
  onResult: (result: 'again' | 'hard' | 'good' | 'easy') => void;
  showAnswer?: boolean;
  onToggleAnswer: () => void;
}

export function WordCard({ word, onResult, showAnswer, onToggleAnswer }: WordCardProps) {
  const flipAnim = useRef(new Animated.Value(0)).current;
  const [isFlipped, setIsFlipped] = useState(false);

  const flipCard = () => {
    Animated.spring(flipAnim, {
      toValue: isFlipped ? 0 : 1,
      useNativeDriver: true,
    }).start();
    setIsFlipped(!isFlipped);
    onToggleAnswer();
  };

  const frontInterpolate = flipAnim.interpolate({
    inputRange: [0, 1],
    outputRange: ['0deg', '180deg'],
  });

  const backInterpolate = flipAnim.interpolate({
    inputRange: [0, 1],
    outputRange: ['180deg', '360deg'],
  });

  const frontAnimatedStyle = {
    transform: [{ rotateY: frontInterpolate }],
  };

  const backAnimatedStyle = {
    transform: [{ rotateY: backInterpolate }],
  };

  return (
    <View style={styles.container}>
      {/* 卡片区域 */}
      <TouchableOpacity style={styles.cardContainer} onPress={flipCard} activeOpacity={0.9}>
        {/* 正面 - 单词 */}
        <Animated.View style={[styles.card, styles.cardFront, frontAnimatedStyle]}>
          <Text style={styles.wordText}>{word.word?.word}</Text>
          {word.word?.phonetic && (
            <Text style={styles.phoneticText}>/{word.word.phonetic}/</Text>
          )}
          <Text style={styles.hintText}>点击查看释义</Text>
        </Animated.View>

        {/* 背面 - 释义 */}
        <Animated.View style={[styles.card, styles.cardBack, backAnimatedStyle]}>
          <Text style={styles.wordTitle}>{word.word?.word}</Text>
          {word.word?.meanings?.map((meaning, idx) => (
            <View key={idx} style={styles.meaningContainer}>
              <Text style={styles.partOfSpeech}>{meaning.partOfSpeech}</Text>
              {meaning.definitions?.map((def, defIdx) => (
                <Text key={defIdx} style={styles.definition}>• {def}</Text>
              ))}
            </View>
          ))}
          {word.word?.examples?.map((example, idx) => (
            <Text key={idx} style={styles.example}>{example}</Text>
          ))}
        </Animated.View>
      </TouchableOpacity>

      {/* 评分按钮 - 显示答案后出现 */}
      {showAnswer && (
        <View style={styles.buttonContainer}>
          <TouchableOpacity
            style={[styles.resultButton, styles.againButton]}
            onPress={() => onResult('again')}
          >
            <Text style={styles.buttonText}>再来</Text>
          </TouchableOpacity>
          <TouchableOpacity
            style={[styles.resultButton, styles.hardButton]}
            onPress={() => onResult('hard')}
          >
            <Text style={styles.buttonText}>困难</Text>
          </TouchableOpacity>
          <TouchableOpacity
            style={[styles.resultButton, styles.goodButton]}
            onPress={() => onResult('good')}
          >
            <Text style={styles.buttonText}>良好</Text>
          </TouchableOpacity>
          <TouchableOpacity
            style={[styles.resultButton, styles.easyButton]}
            onPress={() => onResult('easy')}
          >
            <Text style={styles.buttonText}>简单</Text>
          </TouchableOpacity>
        </View>
      )}
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
    padding: 20,
  },
  cardContainer: {
    width: '100%',
    height: 400,
    position: 'relative',
  },
  card: {
    width: '100%',
    height: '100%',
    position: 'absolute',
    backfaceVisibility: 'hidden',
    borderRadius: 16,
    justifyContent: 'center',
    alignItems: 'center',
    padding: 24,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 4 },
    shadowOpacity: 0.15,
    shadowRadius: 12,
    elevation: 5,
  },
  cardFront: {
    backgroundColor: '#fff',
  },
  cardBack: {
    backgroundColor: '#f8fafc',
  },
  wordText: {
    fontSize: 36,
    fontWeight: 'bold',
    color: '#1e293b',
    marginBottom: 12,
  },
  phoneticText: {
    fontSize: 18,
    color: '#64748b',
    marginBottom: 20,
  },
  hintText: {
    fontSize: 14,
    color: '#94a3b8',
    marginTop: 20,
  },
  wordTitle: {
    fontSize: 24,
    fontWeight: 'bold',
    color: '#1e293b',
    marginBottom: 16,
  },
  meaningContainer: {
    marginBottom: 12,
    alignItems: 'center',
  },
  partOfSpeech: {
    fontSize: 14,
    color: '#6366f1',
    fontWeight: '600',
    marginBottom: 4,
  },
  definition: {
    fontSize: 16,
    color: '#334155',
    textAlign: 'center',
    marginBottom: 2,
  },
  example: {
    fontSize: 14,
    color: '#64748b',
    fontStyle: 'italic',
    marginTop: 8,
    textAlign: 'center',
  },
  buttonContainer: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    width: '100%',
    marginTop: 30,
    paddingHorizontal: 10,
  },
  resultButton: {
    paddingVertical: 12,
    paddingHorizontal: 16,
    borderRadius: 8,
    minWidth: 70,
    alignItems: 'center',
  },
  againButton: {
    backgroundColor: '#ef4444',
  },
  hardButton: {
    backgroundColor: '#f97316',
  },
  goodButton: {
    backgroundColor: '#22c55e',
  },
  easyButton: {
    backgroundColor: '#3b82f6',
  },
  buttonText: {
    color: '#fff',
    fontWeight: '600',
    fontSize: 14,
  },
});