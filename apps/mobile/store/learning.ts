import { create } from 'zustand';
import type { LearningWord, LearningResult, LearningStats } from '@abandon/types';
import client from '../api/client';

interface LearningState {
  // 今日词汇
  newWords: LearningWord[];
  reviewWords: LearningWord[];
  currentWordIndex: number;
  isLearning: boolean;
  learningMode: 'new' | 'review';

  // 统计
  stats: LearningStats | null;
  todayLearned: number;
  todayReviewed: number;

  // 加载状态
  isLoading: boolean;
  error: string | null;

  // Actions
  fetchTodayWords: () => Promise<void>;
  fetchStats: () => Promise<void>;
  startLearning: (mode: 'new' | 'review') => void;
  stopLearning: () => void;
  nextWord: () => void;
  submitResult: (result: LearningResult) => Promise<void>;
  reset: () => void;
}

export const useLearningStore = create<LearningState>((set, get) => ({
  newWords: [],
  reviewWords: [],
  currentWordIndex: 0,
  isLearning: false,
  learningMode: 'new',
  stats: null,
  todayLearned: 0,
  todayReviewed: 0,
  isLoading: false,
  error: null,

  fetchTodayWords: async () => {
    set({ isLoading: true, error: null });
    try {
      const response = await client.get('/api/learning/today');
      set({
        newWords: response.data.new_words,
        reviewWords: response.data.review_words,
        isLoading: false,
      });
    } catch (error) {
      set({ error: '获取今日词汇失败', isLoading: false });
    }
  },

  fetchStats: async () => {
    try {
      const response = await client.get('/api/learning/stats');
      set({ stats: response.data });
    } catch (error) {
      console.error('获取统计失败:', error);
    }
  },

  startLearning: (mode) => {
    set({
      isLearning: true,
      learningMode: mode,
      currentWordIndex: 0,
    });
  },

  stopLearning: () => {
    set({
      isLearning: false,
      currentWordIndex: 0,
    });
  },

  nextWord: () => {
    const { currentWordIndex, learningMode, newWords, reviewWords } = get();
    const words = learningMode === 'new' ? newWords : reviewWords;
    if (currentWordIndex < words.length - 1) {
      set({ currentWordIndex: currentWordIndex + 1 });
    } else {
      set({ isLearning: false, currentWordIndex: 0 });
    }
  },

  submitResult: async (result) => {
    const { currentWordIndex, learningMode, newWords, reviewWords, todayLearned, todayReviewed } = get();
    const words = learningMode === 'new' ? newWords : reviewWords;
    const currentWord = words[currentWordIndex];

    if (!currentWord) return;

    try {
      await client.post('/api/learning/review', {
        word_id: currentWord.wordId,
        result: result,
      });

      // 更新今日计数
      if (learningMode === 'new') {
        set({ todayLearned: todayLearned + 1 });
      } else {
        set({ todayReviewed: todayReviewed + 1 });
      }

      // 下一个单词
      get().nextWord();
    } catch (error) {
      console.error('提交复习结果失败:', error);
    }
  },

  reset: () => {
    set({
      newWords: [],
      reviewWords: [],
      currentWordIndex: 0,
      isLearning: false,
      todayLearned: 0,
      todayReviewed: 0,
      error: null,
    });
  },
}));