import {
  View,
  Text,
  StyleSheet,
  TouchableOpacity,
  ScrollView,
  Animated,
} from 'react-native';
import React, { useEffect, useRef } from 'react';
import { useRouter } from 'expo-router';

interface LearningResult {
  totalWords: number;
  correctCount: number;
  wrongCount: number;
  duration: number; // 秒
  mode: 'card' | 'choice' | 'spelling';
}

interface LearningResultScreenProps {
  result: LearningResult;
}

export function LearningResultScreen({ result }: LearningResultScreenProps) {
  const router = useRouter();
  const progressAnim = useRef(new Animated.Value(0)).current;

  const accuracy = result.totalWords > 0
    ? Math.round((result.correctCount / result.totalWords) * 100)
    : 0;

  const formatDuration = (seconds: number) => {
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${mins}分${secs}秒`;
  };

  useEffect(() => {
    Animated.timing(progressAnim, {
      toValue: accuracy / 100,
      duration: 1000,
      useNativeDriver: false,
    }).start();
  }, [accuracy]);

  const handleContinue = () => {
    router.back();
  };

  const handleShare = () => {
    // 分享功能
  };

  return (
    <ScrollView style={styles.container}>
      {/* 标题 */}
      <View style={styles.header}>
        <Text style={styles.title}>学习完成!</Text>
        <Text style={styles.subtitle}>继续保持，每天都有进步</Text>
      </View>

      {/* 主要统计 */}
      <View style={styles.mainStats}>
        <View style={styles.accuracyContainer}>
          <Text style={styles.accuracyLabel}>正确率</Text>
          <Text style={styles.accuracyValue}>{accuracy}%</Text>
          <View style={styles.progressBar}>
            <Animated.View
              style={[
                styles.progressFill,
                {
                  width: progressAnim.interpolate({
                    inputRange: [0, 1],
                    outputRange: ['0%', '100%'],
                  }),
                },
              ]}
            />
          </View>
        </View>
      </View>

      {/* 详细统计 */}
      <View style={styles.statsCard}>
        <View style={styles.statRow}>
          <View style={styles.statItem}>
            <Text style={styles.statValue}>{result.totalWords}</Text>
            <Text style={styles.statLabel}>总词数</Text>
          </View>
          <View style={styles.statDivider} />
          <View style={styles.statItem}>
            <Text style={[styles.statValue, { color: '#22c55e' }]}>
              {result.correctCount}
            </Text>
            <Text style={styles.statLabel}>正确</Text>
          </View>
          <View style={styles.statDivider} />
          <View style={styles.statItem}>
            <Text style={[styles.statValue, { color: '#ef4444' }]}>
              {result.wrongCount}
            </Text>
            <Text style={styles.statLabel}>错误</Text>
          </View>
        </View>

        <View style={styles.divider} />

        <View style={styles.statRow}>
          <View style={styles.statItem}>
            <Text style={styles.statValue}>{formatDuration(result.duration)}</Text>
            <Text style={styles.statLabel}>用时</Text>
          </View>
          <View style={styles.statDivider} />
          <View style={styles.statItem}>
            <Text style={styles.statValue}>
              {Math.round(result.duration / result.totalWords)}秒
            </Text>
            <Text style={styles.statLabel}>平均/词</Text>
          </View>
        </View>
      </View>

      {/* 学习模式 */}
      <View style={styles.modeCard}>
        <Text style={styles.modeLabel}>学习模式</Text>
        <Text style={styles.modeValue}>
          {result.mode === 'card' ? '卡片模式' :
           result.mode === 'choice' ? '选择题模式' : '拼写模式'}
        </Text>
      </View>

      {/* 操作按钮 */}
      <View style={styles.actions}>
        <TouchableOpacity style={styles.shareButton} onPress={handleShare}>
          <Text style={styles.shareButtonText}>分享成绩</Text>
        </TouchableOpacity>

        <TouchableOpacity style={styles.continueButton} onPress={handleContinue}>
          <Text style={styles.continueButtonText}>继续学习</Text>
        </TouchableOpacity>
      </View>
    </ScrollView>
  );
}

// 默认导出页面组件
export default function ResultScreen() {
  // 从路由参数获取结果，或使用默认值
  const result: LearningResult = {
    totalWords: 20,
    correctCount: 16,
    wrongCount: 4,
    duration: 180,
    mode: 'card',
  };

  return <LearningResultScreen result={result} />;
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#f8fafc',
  },
  header: {
    padding: 20,
    paddingTop: 60,
    alignItems: 'center',
    backgroundColor: '#6366f1',
  },
  title: {
    fontSize: 28,
    fontWeight: 'bold',
    color: '#fff',
  },
  subtitle: {
    fontSize: 14,
    color: '#e0e7ff',
    marginTop: 8,
  },
  mainStats: {
    padding: 20,
    marginTop: -20,
  },
  accuracyContainer: {
    backgroundColor: '#fff',
    borderRadius: 16,
    padding: 24,
    alignItems: 'center',
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 8,
    elevation: 3,
  },
  accuracyLabel: {
    fontSize: 14,
    color: '#64748b',
  },
  accuracyValue: {
    fontSize: 48,
    fontWeight: 'bold',
    color: '#6366f1',
    marginTop: 8,
  },
  progressBar: {
    width: '100%',
    height: 8,
    backgroundColor: '#e2e8f0',
    borderRadius: 4,
    marginTop: 16,
    overflow: 'hidden',
  },
  progressFill: {
    height: '100%',
    backgroundColor: '#6366f1',
    borderRadius: 4,
  },
  statsCard: {
    backgroundColor: '#fff',
    margin: 20,
    borderRadius: 16,
    padding: 20,
  },
  statRow: {
    flexDirection: 'row',
    justifyContent: 'space-around',
  },
  statItem: {
    alignItems: 'center',
    flex: 1,
  },
  statValue: {
    fontSize: 24,
    fontWeight: 'bold',
    color: '#1e293b',
  },
  statLabel: {
    fontSize: 12,
    color: '#64748b',
    marginTop: 4,
  },
  statDivider: {
    width: 1,
    backgroundColor: '#e2e8f0',
  },
  divider: {
    height: 1,
    backgroundColor: '#f1f5f9',
    marginVertical: 16,
  },
  modeCard: {
    backgroundColor: '#fff',
    marginHorizontal: 20,
    borderRadius: 16,
    padding: 16,
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
  },
  modeLabel: {
    fontSize: 14,
    color: '#64748b',
  },
  modeValue: {
    fontSize: 16,
    fontWeight: '600',
    color: '#1e293b',
  },
  actions: {
    padding: 20,
    paddingBottom: 40,
  },
  shareButton: {
    backgroundColor: '#f1f5f9',
    paddingVertical: 16,
    borderRadius: 12,
    alignItems: 'center',
    marginBottom: 12,
  },
  shareButtonText: {
    fontSize: 16,
    color: '#64748b',
    fontWeight: '600',
  },
  continueButton: {
    backgroundColor: '#6366f1',
    paddingVertical: 16,
    borderRadius: 12,
    alignItems: 'center',
  },
  continueButtonText: {
    fontSize: 16,
    color: '#fff',
    fontWeight: '600',
  },
});