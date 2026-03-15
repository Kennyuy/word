import {
  View,
  Text,
  StyleSheet,
  TouchableOpacity,
  ScrollView,
  ActivityIndicator,
} from 'react-native';
import React, { useEffect, useState } from 'react';
import { useRouter } from 'expo-router';
import { useLearningStore } from '../../store/learning';

export default function LearnScreen() {
  const router = useRouter();
  const {
    newWords,
    reviewWords,
    isLoading,
    fetchTodayWords,
    fetchStats,
    startLearning,
  } = useLearningStore();

  useEffect(() => {
    fetchTodayWords();
    fetchStats();
  }, []);

  if (isLoading) {
    return (
      <View style={styles.loadingContainer}>
        <ActivityIndicator size="large" color="#6366f1" />
      </View>
    );
  }

  const totalNew = newWords.length;
  const totalReview = reviewWords.length;
  const totalWords = totalNew + totalReview;

  return (
    <ScrollView style={styles.container}>
      {/* 今日学习概览 */}
      <View style={styles.header}>
        <Text style={styles.title}>今日学习</Text>
        <Text style={styles.subtitle}>还有 {totalWords} 个单词待学习</Text>
      </View>

      {/* 学习进度卡片 */}
      <View style={styles.progressCard}>
        <View style={styles.progressItem}>
          <Text style={styles.progressNumber}>{totalNew}</Text>
          <Text style={styles.progressLabel}>新词</Text>
        </View>
        <View style={styles.divider} />
        <View style={styles.progressItem}>
          <Text style={styles.progressNumber}>{totalReview}</Text>
          <Text style={styles.progressLabel}>复习</Text>
        </View>
      </View>

      {/* 开始学习按钮 */}
      {totalWords > 0 ? (
        <View style={styles.actionContainer}>
          {totalNew > 0 && (
            <TouchableOpacity
              style={[styles.actionButton, styles.newButton]}
              onPress={() => {
                startLearning('new');
                router.push('/learn/session');
              }}
            >
              <Text style={styles.actionButtonText}>学习新词</Text>
              <Text style={styles.actionButtonSubtext}>{totalNew} 个单词</Text>
            </TouchableOpacity>
          )}

          {totalReview > 0 && (
            <TouchableOpacity
              style={[styles.actionButton, styles.reviewButton]}
              onPress={() => {
                startLearning('review');
                router.push('/learn/session');
              }}
            >
              <Text style={styles.actionButtonText}>复习单词</Text>
              <Text style={styles.actionButtonSubtext}>{totalReview} 个单词</Text>
            </TouchableOpacity>
          )}
        </View>
      ) : (
        <View style={styles.emptyContainer}>
          <Text style={styles.emptyText}>今日学习任务已完成</Text>
          <Text style={styles.emptySubtext}>继续保持，明天见！</Text>
        </View>
      )}

      {/* 学习提示 */}
      <View style={styles.tipsContainer}>
        <Text style={styles.tipsTitle}>学习提示</Text>
        <Text style={styles.tipsText}>
          • 每天坚持学习新词汇{'\n'}
          • 及时复习巩固记忆{'\n'}
          • 使用间隔重复提高效率
        </Text>
      </View>
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#f8fafc',
  },
  loadingContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
  },
  header: {
    padding: 20,
    paddingTop: 60,
    backgroundColor: '#6366f1',
  },
  title: {
    fontSize: 28,
    fontWeight: 'bold',
    color: '#fff',
  },
  subtitle: {
    fontSize: 16,
    color: '#e0e7ff',
    marginTop: 4,
  },
  progressCard: {
    flexDirection: 'row',
    backgroundColor: '#fff',
    margin: 20,
    marginTop: -20,
    borderRadius: 16,
    padding: 20,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 8,
    elevation: 3,
  },
  progressItem: {
    flex: 1,
    alignItems: 'center',
  },
  progressNumber: {
    fontSize: 36,
    fontWeight: 'bold',
    color: '#6366f1',
  },
  progressLabel: {
    fontSize: 14,
    color: '#64748b',
    marginTop: 4,
  },
  divider: {
    width: 1,
    backgroundColor: '#e2e8f0',
    marginHorizontal: 20,
  },
  actionContainer: {
    padding: 20,
  },
  actionButton: {
    padding: 20,
    borderRadius: 16,
    marginBottom: 12,
    alignItems: 'center',
  },
  newButton: {
    backgroundColor: '#6366f1',
  },
  reviewButton: {
    backgroundColor: '#22c55e',
  },
  actionButtonText: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#fff',
  },
  actionButtonSubtext: {
    fontSize: 14,
    color: 'rgba(255, 255, 255, 0.8)',
    marginTop: 4,
  },
  emptyContainer: {
    alignItems: 'center',
    padding: 40,
  },
  emptyText: {
    fontSize: 18,
    fontWeight: '600',
    color: '#1e293b',
  },
  emptySubtext: {
    fontSize: 14,
    color: '#64748b',
    marginTop: 8,
  },
  tipsContainer: {
    margin: 20,
    padding: 20,
    backgroundColor: '#fff',
    borderRadius: 16,
  },
  tipsTitle: {
    fontSize: 16,
    fontWeight: '600',
    color: '#1e293b',
    marginBottom: 12,
  },
  tipsText: {
    fontSize: 14,
    color: '#64748b',
    lineHeight: 24,
  },
});