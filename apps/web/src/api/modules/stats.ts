/**
 * 统计模块相关API
 */

import { apiClient } from '../client';

// ============ 类型定义 ============

export interface LearningCurvePoint {
  date: string;
  words_learned: number;
  words_reviewed: number;
  accuracy: number;
  study_time: number;
}

export interface LearningCurveResponse {
  period: string;
  data: LearningCurvePoint[];
}

export interface VocabularyGrowthPoint {
  date: string;
  total_words: number;
  new_words: number;
  mastered_words: number;
}

export interface VocabularyGrowthResponse {
  period: string;
  data: VocabularyGrowthPoint[];
}

export interface WeeklyStats {
  week_start: string;
  week_end: string;
  total_learned: number;
  total_reviewed: number;
  total_correct: number;
  total_wrong: number;
  accuracy: number;
  total_time: number;
  active_days: number;
  daily_goal: number;
  goal_achieved_days: number;
}

export interface MonthlyStats {
  month: number;
  year: number;
  total_learned: number;
  total_reviewed: number;
  total_correct: number;
  total_wrong: number;
  accuracy: number;
  total_time: number;
  active_days: number;
  daily_goal: number;
  goal_achieved_days: number;
}

export interface YearlyStats {
  year: number;
  total_learned: number;
  total_reviewed: number;
  accuracy: number;
  total_time: number;
  active_days: number;
  total_words: number;
  mastered_words: number;
}

export interface AccuracyDistribution {
  excellent: number; // 90-100%
  good: number; // 70-89%
  average: number; // 50-69%
  poor: number; // 0-49%
}

export interface StudyTimeDistribution {
  morning: number; // 6-12
  afternoon: number; // 12-18
  evening: number; // 18-24
  night: number; // 0-6
}

export interface LearningAnalytics {
  strengths: string[];
  weaknesses: string[];
  suggestions: string[];
  best_study_time: string | null;
  average_session_time: number;
}

export interface LeaderboardEntry {
  rank: number;
  user_id: number;
  username: string;
  avatar_url: string | null;
  score: number;
  is_current_user: boolean;
}

export interface LeaderboardResponse {
  period: string;
  type: string;
  updated_at: string;
  entries: LeaderboardEntry[];
  my_rank: number | null;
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

export interface ReportResponse {
  period_start: string;
  period_end: string;
  total_learned: number;
  total_reviewed: number;
  accuracy: number;
  total_time: number;
  active_days: number;
  best_day: string | null;
  best_accuracy: number;
  streak_days: number;
  suggestions: string[];
}

// ============ API 函数 ============

/**
 * 获取统计概览
 */
export async function getStatsOverview(): Promise<Record<string, unknown>> {
  const response = await apiClient.get('/stats/overview');
  return response.data;
}

/**
 * 获取本周统计
 */
export async function getWeeklyStats(): Promise<WeeklyStats> {
  const response = await apiClient.get('/stats/weekly');
  return response.data;
}

/**
 * 获取本月统计
 */
export async function getMonthlyStats(): Promise<MonthlyStats> {
  const response = await apiClient.get('/stats/monthly');
  return response.data;
}

/**
 * 获取本年统计
 */
export async function getYearlyStats(): Promise<YearlyStats> {
  const response = await apiClient.get('/stats/yearly');
  return response.data;
}

/**
 * 获取学习曲线
 */
export async function getLearningCurve(period: string = 'month'): Promise<LearningCurveResponse> {
  const response = await apiClient.get('/stats/curve', { params: { period } });
  return response.data;
}

/**
 * 获取词汇增长趋势
 */
export async function getVocabularyGrowth(period: string = 'month'): Promise<VocabularyGrowthResponse> {
  const response = await apiClient.get('/stats/vocabulary-growth', { params: { period } });
  return response.data;
}

/**
 * 获取正确率分布
 */
export async function getAccuracyDistribution(): Promise<AccuracyDistribution> {
  const response = await apiClient.get('/stats/accuracy-distribution');
  return response.data;
}

/**
 * 获取学习时间分布
 */
export async function getStudyTimeDistribution(): Promise<StudyTimeDistribution> {
  const response = await apiClient.get('/stats/study-time-distribution');
  return response.data;
}

/**
 * 获取学习分析洞察
 */
export async function getLearningAnalytics(): Promise<LearningAnalytics> {
  const response = await apiClient.get('/stats/analytics');
  return response.data;
}

/**
 * 获取排行榜
 */
export async function getLeaderboard(
  period: string = 'weekly',
  type: string = 'words',
  limit: number = 50
): Promise<LeaderboardResponse> {
  const response = await apiClient.get('/leaderboard', { params: { period, type, limit } });
  return response.data;
}

/**
 * 获取成就列表
 */
export async function getAchievements(): Promise<Achievement[]> {
  const response = await apiClient.get('/achievements');
  return response.data;
}

/**
 * 检查成就解锁
 */
export async function checkAchievements(): Promise<Achievement[]> {
  const response = await apiClient.post('/achievements/check');
  return response.data;
}

/**
 * 获取周学习报告
 */
export async function getWeeklyReport(): Promise<ReportResponse> {
  const response = await apiClient.get('/achievements/report/weekly');
  return response.data;
}

/**
 * 获取月学习报告
 */
export async function getMonthlyReport(): Promise<ReportResponse> {
  const response = await apiClient.get('/achievements/report/monthly');
  return response.data;
}