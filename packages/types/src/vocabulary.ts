/**
 * 词库相关类型定义
 */

/** 单词 */
export interface Word {
  id: string;
  word: string;
  phonetic?: string;
  meanings: WordMeaning[];
  examples?: string[];
  audioUrl?: string;
  createdAt: string;
}

/** 单词释义 */
export interface WordMeaning {
  partOfSpeech: string;
  definitions: string[];
  synonyms?: string[];
  antonyms?: string[];
}

/** 词书 */
export interface VocabularyBook {
  id: string;
  name: string;
  description?: string;
  cover?: string;
  wordCount: number;
  language: string;
  category: string;
  isCustom: boolean;
  createdAt: string;
}

/** 学习计划中的单词 */
export interface LearningWord {
  id: string;
  wordId: string;
  word: Word;
  bookId: string;
  status: LearningStatus;
  easeFactor: number;
  interval: number;
  repetitions: number;
  nextReviewAt: string;
  lastReviewAt?: string;
  createdAt: string;
}

/** 学习状态 */
export type LearningStatus = 'new' | 'learning' | 'review' | 'mastered';