/**
 * 学习模块相关API
 */

import { apiClient } from '../client';

// ============ 类型定义 ============

export interface UserWord {
  id: number;
  word_id: number;
  word: string;
  status: 0 | 1 | 2; // 0:新词 1:学习中 2:已掌握
  mastery_level: number;
  easiness_factor: number;
  interval: number;
  next_review_at: string | null;
}

export interface TodayWords {
  new_words: UserWord[];
  review_words: UserWord[];
  total_new: number;
  total_review: number;
}

export interface LearningRecord {
  id: number;
  user_id: number;
  word_id: number;
  is_correct: boolean;
  response_time: number;
  quality: number;
  mode: string;
  created_at: string;
}

export interface LearningRecordCreate {
  word_id: number;
  is_correct: boolean;
  response_time: number;
  quality: number; // 0-5, SM-2质量评分
  mode?: 'card' | 'choice' | 'spell' | 'listen';
}

export interface DailyStats {
  date: string;
  words_learned: number;
  words_reviewed: number;
  words_correct: number;
  words_wrong: number;
  accuracy: number;
  study_time: number; // 秒
}

export interface CalendarDay {
  date: string;
  words_learned: number;
  words_reviewed: number;
  study_time: number;
  has_record: boolean;
}

export interface Achievement {
  id: number;
  code: string;
  name: string;
  description: string;
  icon: string | null;
  points: number;
  unlocked: boolean;
  unlocked_at: string | null;
}

export interface LearningStats {
  total_words: number;
  mastered_words: number;
  learning_words: number;
  new_words: number;
  total_study_time: number; // 秒
  total_days: number;
  current_streak: number;
  longest_streak: number;
  accuracy: number;
}

export interface MessageResponse {
  message: string;
}

// ============ API 函数 ============

/**
 * 获取今日学习词汇
 */
export async function getTodayWords(params: {
  new_limit?: number;
  review_limit?: number;
} = {}): Promise<TodayWords> {
  const response = await apiClient.get('/learning/today', { params });
  return response.data;
}

/**
 * 提交复习结果
 */
export async function submitReview(data: LearningRecordCreate): Promise<LearningRecord> {
  const response = await apiClient.post('/learning/review', data);
  return response.data;
}

/**
 * 获取学习统计汇总
 */
export async function getLearningStats(): Promise<LearningStats> {
  const response = await apiClient.get('/learning/stats');
  return response.data;
}

/**
 * 获取每日统计
 */
export async function getDailyStats(date?: string): Promise<DailyStats | null> {
  const response = await apiClient.get('/learning/stats/daily', {
    params: date ? { target_date: date } : undefined,
  });
  return response.data;
}

/**
 * 获取打卡日历
 */
export async function getCalendar(year: number, month: number): Promise<CalendarDay[]> {
  const response = await apiClient.get('/learning/calendar', {
    params: { year, month },
  });
  return response.data;
}

/**
 * 获取成就列表
 */
export async function getAchievements(): Promise<Achievement[]> {
  const response = await apiClient.get('/learning/achievements');
  return response.data;
}

/**
 * 开始学习会话
 */
export async function startSession(data: {
  mode?: 'card' | 'choice' | 'spelling';
  book_id?: number;
  new_limit?: number;
  review_limit?: number;
} = {}): Promise<SessionProgress> {
  const response = await apiClient.post('/learning/start', data);
  return response.data;
}

// ============ 选择题模式 ============

export interface ChoiceOption {
  id: number;
  text: string;
  is_correct: boolean;
}

export interface ChoiceQuestion {
  word_id: number;
  word: string;
  question_type: string;
  options: ChoiceOption[];
}

export interface ChoiceAnswerSubmit {
  word_id: number;
  selected_option_id: number;
  response_time: number; // 毫秒
}

export interface ChoiceAnswerResult {
  word_id: number;
  is_correct: boolean;
  correct_option_id: number;
  quality: number;
}

/**
 * 获取选择题题目
 */
export async function getChoiceQuestion(
  wordId: number,
  questionType: 'definition_to_word' | 'word_to_definition' = 'definition_to_word'
): Promise<ChoiceQuestion> {
  const response = await apiClient.get(`/learning/choice/${wordId}`, {
    params: { question_type: questionType },
  });
  return response.data;
}

/**
 * 提交选择题答案
 */
export async function submitChoiceAnswer(data: ChoiceAnswerSubmit): Promise<ChoiceAnswerResult> {
  const response = await apiClient.post('/learning/choice/answer', data);
  return response.data;
}

// ============ 拼写模式 ============

export interface SpellingQuestion {
  word_id: number;
  definition: string;
  phonetic: string | null;
  hint: string | null;
}

export interface SpellingAnswerSubmit {
  word_id: number;
  user_input: string;
  response_time: number; // 毫秒
}

export interface SpellingAnswerResult {
  word_id: number;
  is_correct: boolean;
  correct_word: string;
  user_input: string;
  similarity: number;
  quality: number;
}

/**
 * 获取拼写题题目
 */
export async function getSpellingQuestion(
  wordId: number,
  showHint: boolean = false
): Promise<SpellingQuestion> {
  const response = await apiClient.get(`/learning/spell/${wordId}`, {
    params: { show_hint: showHint },
  });
  return response.data;
}

/**
 * 提交拼写答案
 */
export async function submitSpellingAnswer(data: SpellingAnswerSubmit): Promise<SpellingAnswerResult> {
  const response = await apiClient.post('/learning/spell/answer', data);
  return response.data;
}

// ============ 学习会话 ============

export interface SessionProgress {
  session_id: string;
  status: 'active' | 'paused' | 'completed';
  mode: string;
  total_words: number;
  learned_words: number;
  correct_count: number;
  wrong_count: number;
  start_time: string;
  elapsed_time: number;
}

export interface SessionResult {
  session_id: string;
  status: string;
  mode: string;
  total_words: number;
  learned_words: number;
  correct_count: number;
  wrong_count: number;
  accuracy: number;
  total_time: number;
  start_time: string;
  end_time: string;
}

/**
 * 暂停学习会话
 */
export async function pauseSession(sessionId: string): Promise<SessionProgress> {
  const response = await apiClient.post(`/learning/session/${sessionId}/pause`);
  return response.data;
}

/**
 * 恢复学习会话
 */
export async function resumeSession(sessionId: string): Promise<SessionProgress> {
  const response = await apiClient.post(`/learning/session/${sessionId}/resume`);
  return response.data;
}

/**
 * 完成学习会话
 */
export async function completeSession(sessionId: string): Promise<SessionResult> {
  const response = await apiClient.post(`/learning/session/${sessionId}/complete`);
  return response.data;
}

/**
 * 获取会话进度
 */
export async function getSessionProgress(sessionId: string): Promise<SessionProgress> {
  const response = await apiClient.get(`/learning/session/${sessionId}`);
  return response.data;
}