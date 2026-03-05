/**
 * 学习相关类型定义
 */

/** 学习记录 */
export interface LearningRecord {
  id: string;
  userId: string;
  wordId: string;
  result: LearningResult;
  duration: number;
  reviewedAt: string;
}

/** 学习结果 */
export type LearningResult = 'again' | 'hard' | 'good' | 'easy';

/** 学习统计 */
export interface LearningStats {
  totalWords: number;
  masteredWords: number;
  learningWords: number;
  newWords: number;
  todayLearned: number;
  todayReviewed: number;
  streak: number;
  longestStreak: number;
}

/** 复习调度结果 (SM-2算法) */
export interface ReviewSchedule {
  wordId: string;
  nextReviewAt: string;
  interval: number;
  easeFactor: number;
  repetitions: number;
}

/** 学习会话 */
export interface LearningSession {
  id: string;
  userId: string;
  bookId: string;
  mode: LearningMode;
  words: string[];
  currentIndex: number;
  startTime: string;
  endTime?: string;
}

/** 学习模式 */
export type LearningMode = 'flashcard' | 'multiple-choice' | 'spelling' | 'listening';