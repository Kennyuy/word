import {
  View,
  Text,
  StyleSheet,
  TouchableOpacity,
  Animated,
  Dimensions,
  PanResponder,
} from 'react-native';
import React, { useRef, useState, useEffect } from 'react';
import type { LearningWord } from '@abandon/types';

const { width } = Dimensions.get('window');
const SWIPE_THRESHOLD = width * 0.25;

interface GestureCardProps {
  word: LearningWord;
  onSwipeLeft: () => void;  // 不认识
  onSwipeRight: () => void; // 认识
  onSwipeUp?: () => void;   // 收藏
}

export function GestureCard({ word, onSwipeLeft, onSwipeRight, onSwipeUp }: GestureCardProps) {
  const [showAnswer, setShowAnswer] = useState(false);
  const position = useRef(new Animated.ValueXY()).current;
  const rotate = position.x.interpolate({
    inputRange: [-width / 2, 0, width / 2],
    outputRange: ['-15deg', '0deg', '15deg'],
    extrapolate: 'clamp',
  });

  useEffect(() => {
    setShowAnswer(false);
  }, [word]);

  const panResponder = useRef(
    PanResponder.create({
      onStartShouldSetPanResponder: () => true,
      onPanResponderMove: (_, gesture) => {
        position.setValue({ x: gesture.dx, y: gesture.dy });
      },
      onPanResponderRelease: (_, gesture) => {
        if (gesture.dx > SWIPE_THRESHOLD) {
          // 右滑 - 认识
          forceSwipe('right');
        } else if (gesture.dx < -SWIPE_THRESHOLD) {
          // 左滑 - 不认识
          forceSwipe('left');
        } else if (gesture.dy < -SWIPE_THRESHOLD && onSwipeUp) {
          // 上滑 - 收藏
          forceSwipe('up');
        } else {
          resetPosition();
        }
      },
    })
  ).current;

  const forceSwipe = (direction: 'left' | 'right' | 'up') => {
    const x = direction === 'left' ? -width : direction === 'right' ? width : 0;
    const y = direction === 'up' ? -width : 0;

    Animated.timing(position, {
      toValue: { x, y },
      duration: 250,
      useNativeDriver: false,
    }).start(() => {
      position.setValue({ x: 0, y: 0 });
      if (direction === 'left') onSwipeLeft();
      if (direction === 'right') onSwipeRight();
      if (direction === 'up' && onSwipeUp) onSwipeUp();
    });
  };

  const resetPosition = () => {
    Animated.spring(position, {
      toValue: { x: 0, y: 0 },
      useNativeDriver: false,
    }).start();
  };

  const flipCard = () => {
    setShowAnswer(!showAnswer);
  };

  // 提示标签
  const likeOpacity = position.x.interpolate({
    inputRange: [0, SWIPE_THRESHOLD],
    outputRange: [0, 1],
    extrapolate: 'clamp',
  });

  const nopeOpacity = position.x.interpolate({
    inputRange: [-SWIPE_THRESHOLD, 0],
    outputRange: [1, 0],
    extrapolate: 'clamp',
  });

  return (
    <View style={styles.container}>
      <Animated.View
        {...panResponder.panHandlers}
        style={[
          styles.card,
          {
            transform: [
              { translateX: position.x },
              { translateY: position.y },
              { rotate },
            ],
          },
        ]}
      >
        {/* 认识标签 */}
        <Animated.View
          style={[
            styles.label,
            styles.likeLabel,
            { opacity: likeOpacity },
          ]}
        >
          <Text style={styles.labelText}>认识</Text>
        </Animated.View>

        {/* 不认识标签 */}
        <Animated.View
          style={[
            styles.label,
            styles.nopeLabel,
            { opacity: nopeOpacity },
          ]}
        >
          <Text style={styles.labelText}>不认识</Text>
        </Animated.View>

        {/* 卡片内容 */}
        <TouchableOpacity
          style={styles.cardContent}
          activeOpacity={0.9}
          onPress={flipCard}
        >
          {!showAnswer ? (
            <>
              <Text style={styles.word}>{word.word}</Text>
              {word.phonetic && (
                <Text style={styles.phonetic}>/{word.phonetic}/</Text>
              )}
              <Text style={styles.hint}>点击查看释义</Text>
            </>
          ) : (
            <>
              <Text style={styles.word}>{word.word}</Text>
              <Text style={styles.meaning}>{word.meaning}</Text>
              {word.example && (
                <Text style={styles.example}>{word.example}</Text>
              )}
            </>
          )}
        </TouchableOpacity>
      </Animated.View>

      {/* 底部按钮 */}
      <View style={styles.actions}>
        <TouchableOpacity
          style={[styles.actionButton, styles.nopeButton]}
          onPress={() => forceSwipe('left')}
        >
          <Text style={styles.actionButtonText}>✗</Text>
        </TouchableOpacity>

        <TouchableOpacity
          style={[styles.actionButton, styles.flipButton]}
          onPress={flipCard}
        >
          <Text style={styles.actionButtonText}>⟳</Text>
        </TouchableOpacity>

        <TouchableOpacity
          style={[styles.actionButton, styles.likeButton]}
          onPress={() => forceSwipe('right')}
        >
          <Text style={styles.actionButtonText}>✓</Text>
        </TouchableOpacity>
      </View>

      {/* 提示 */}
      <View style={styles.swipeHint}>
        <Text style={styles.swipeHintText}>← 左滑不认识 | 右滑认识 →</Text>
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
  },
  card: {
    width: width - 40,
    height: 400,
    backgroundColor: '#fff',
    borderRadius: 20,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 4 },
    shadowOpacity: 0.15,
    shadowRadius: 12,
    elevation: 5,
  },
  label: {
    position: 'absolute',
    top: 20,
    padding: 8,
    borderRadius: 8,
    zIndex: 1,
  },
  likeLabel: {
    right: 20,
    backgroundColor: '#dcfce7',
    borderWidth: 2,
    borderColor: '#22c55e',
  },
  nopeLabel: {
    left: 20,
    backgroundColor: '#fee2e2',
    borderWidth: 2,
    borderColor: '#ef4444',
  },
  labelText: {
    fontSize: 18,
    fontWeight: 'bold',
  },
  cardContent: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
    padding: 24,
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
  meaning: {
    fontSize: 20,
    color: '#334155',
    textAlign: 'center',
    marginTop: 16,
  },
  example: {
    fontSize: 14,
    color: '#64748b',
    fontStyle: 'italic',
    textAlign: 'center',
    marginTop: 16,
    paddingHorizontal: 20,
  },
  hint: {
    fontSize: 14,
    color: '#94a3b8',
    marginTop: 24,
  },
  actions: {
    flexDirection: 'row',
    justifyContent: 'center',
    marginTop: 24,
  },
  actionButton: {
    width: 60,
    height: 60,
    borderRadius: 30,
    justifyContent: 'center',
    alignItems: 'center',
    marginHorizontal: 12,
  },
  nopeButton: {
    backgroundColor: '#fee2e2',
    borderWidth: 2,
    borderColor: '#ef4444',
  },
  flipButton: {
    backgroundColor: '#f1f5f9',
    borderWidth: 2,
    borderColor: '#94a3b8',
  },
  likeButton: {
    backgroundColor: '#dcfce7',
    borderWidth: 2,
    borderColor: '#22c55e',
  },
  actionButtonText: {
    fontSize: 28,
  },
  swipeHint: {
    marginTop: 20,
  },
  swipeHintText: {
    fontSize: 12,
    color: '#94a3b8',
  },
});