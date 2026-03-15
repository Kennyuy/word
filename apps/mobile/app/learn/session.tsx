import { View, Text, StyleSheet, TouchableOpacity, SafeAreaView } from 'react-native';
import React, { useState } from 'react';
import { useRouter } from 'expo-router';
import { useLearningStore } from '../../store/learning';
import { WordCard } from '../../components/learning';

export default function LearningSessionScreen() {
  const router = useRouter();
  const {
    newWords,
    reviewWords,
    currentWordIndex,
    learningMode,
    stopLearning,
    submitResult,
  } = useLearningStore();
  const [showAnswer, setShowAnswer] = useState(false);

  const words = learningMode === 'new' ? newWords : reviewWords;
  const currentWord = words[currentWordIndex];
  const totalWords = words.length;

  if (!currentWord) {
    return (
      <SafeAreaView style={styles.container}>
        <View style={styles.emptyContainer}>
          <Text style={styles.emptyText}>没有待学习的单词</Text>
          <TouchableOpacity
            style={styles.backButton}
            onPress={() => {
              stopLearning();
              router.back();
            }}
          >
            <Text style={styles.backButtonText}>返回</Text>
          </TouchableOpacity>
        </View>
      </SafeAreaView>
    );
  }

  const handleResult = async (result: 'again' | 'hard' | 'good' | 'easy') => {
    await submitResult(result);
    setShowAnswer(false);
  };

  const handleExit = () => {
    stopLearning();
    router.back();
  };

  return (
    <SafeAreaView style={styles.container}>
      {/* 顶部进度条 */}
      <View style={styles.header}>
        <TouchableOpacity onPress={handleExit}>
          <Text style={styles.exitButton}>退出</Text>
        </TouchableOpacity>
        <Text style={styles.progress}>
          {currentWordIndex + 1} / {totalWords}
        </Text>
        <View style={styles.placeholder} />
      </View>

      {/* 进度条 */}
      <View style={styles.progressBar}>
        <View
          style={[
            styles.progressFill,
            { width: `${((currentWordIndex + 1) / totalWords) * 100}%` },
          ]}
        />
      </View>

      {/* 单词卡片 */}
      <WordCard
        word={currentWord}
        onResult={handleResult}
        showAnswer={showAnswer}
        onToggleAnswer={() => setShowAnswer(!showAnswer)}
      />
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#f8fafc',
  },
  header: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    paddingHorizontal: 20,
    paddingVertical: 12,
  },
  exitButton: {
    fontSize: 16,
    color: '#6366f1',
  },
  progress: {
    fontSize: 16,
    fontWeight: '600',
    color: '#1e293b',
  },
  placeholder: {
    width: 40,
  },
  progressBar: {
    height: 4,
    backgroundColor: '#e2e8f0',
    marginHorizontal: 20,
    borderRadius: 2,
  },
  progressFill: {
    height: '100%',
    backgroundColor: '#6366f1',
    borderRadius: 2,
  },
  emptyContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
  },
  emptyText: {
    fontSize: 18,
    color: '#64748b',
    marginBottom: 20,
  },
  backButton: {
    backgroundColor: '#6366f1',
    paddingHorizontal: 24,
    paddingVertical: 12,
    borderRadius: 8,
  },
  backButtonText: {
    color: '#fff',
    fontWeight: '600',
  },
});