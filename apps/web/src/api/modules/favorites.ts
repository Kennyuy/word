/**
 * 生词本相关API
 */

import { apiClient } from '../client';
import type { Word, PaginatedResponse, MessageResponse } from './words';

// ============ 类型定义 ============

export interface FavoriteWord {
  id: number;
  word_id: number;
  word: Word;
  note: string | null;
  created_at: string;
}

export interface AddFavoriteData {
  word_id: number;
  note?: string;
}

export interface UpdateNoteData {
  note: string;
}

export interface FavoriteStatus {
  word_id: number;
  is_favorited: boolean;
}

// ============ API 函数 ============

/**
 * 获取生词本列表
 */
export async function getFavorites(params: {
  page?: number;
  page_size?: number;
} = {}): Promise<PaginatedResponse<Word>> {
  const response = await apiClient.get('/favorites/', { params });
  return response.data;
}

/**
 * 添加词汇到生词本
 */
export async function addToFavorites(
  wordId: number,
  note?: string
): Promise<MessageResponse> {
  const response = await apiClient.post(`/favorites/${wordId}`, null, {
    params: note ? { note } : undefined,
  });
  return response.data;
}

/**
 * 从生词本移除词汇
 */
export async function removeFromFavorites(wordId: number): Promise<MessageResponse> {
  const response = await apiClient.delete(`/favorites/${wordId}`);
  return response.data;
}

/**
 * 更新生词本笔记
 */
export async function updateFavoriteNote(
  wordId: number,
  note: string
): Promise<MessageResponse> {
  const response = await apiClient.patch(`/favorites/${wordId}/note`, null, {
    params: { note },
  });
  return response.data;
}

/**
 * 检查词汇是否在生词本中
 */
export async function checkFavoriteStatus(wordId: number): Promise<FavoriteStatus> {
  const response = await apiClient.get(`/favorites/${wordId}/status`);
  return response.data;
}