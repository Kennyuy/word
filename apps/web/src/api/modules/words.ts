/**
 * 词库相关API
 */

import { apiClient } from '../client';

// ============ 类型定义 ============

export interface WordDefinition {
  id: number;
  word_id: number;
  pos: string | null;
  definition: string;
  definition_cn: string | null;
  example: string | null;
  example_cn: string | null;
}

export interface Word {
  id: number;
  word: string;
  phonetic_us: string | null;
  phonetic_uk: string | null;
  definitions: WordDefinition[];
}

export interface WordBook {
  id: number;
  name: string;
  description: string | null;
  cover_url: string | null;
  author: string | null;
  word_count: number;
  is_public: boolean;
  created_at: string;
}

export interface WordBookDetail extends WordBook {
  words: Word[];
}

export interface WordTag {
  id: number;
  name: string;
}

export interface UserWordBook {
  id: number;
  book_id: number;
  book_name: string;
  progress: number;
  daily_goal: number;
  word_count: number;
}

export interface PaginatedResponse<T> {
  items: T[];
  total: number;
  page: number;
  page_size: number;
  total_pages: number;
}

export interface MessageResponse {
  message: string;
}

// ============ 查询参数 ============

export interface GetWordsParams {
  page?: number;
  page_size?: number;
  keyword?: string;
  tag_id?: number;
}

export interface GetWordBooksParams {
  page?: number;
  page_size?: number;
  keyword?: string;
  is_public?: boolean;
}

export interface CreateWordBookData {
  name: string;
  description?: string;
  cover_url?: string;
  is_public?: boolean;
}

export interface AddUserWordBookData {
  book_id: number;
  daily_goal?: number;
}

// ============ API 函数 ============

/**
 * 获取词汇列表
 */
export async function getWords(params: GetWordsParams = {}): Promise<PaginatedResponse<Word>> {
  const response = await apiClient.get('/words', { params });
  return response.data;
}

/**
 * 获取词汇详情
 */
export async function getWord(wordId: number): Promise<Word> {
  const response = await apiClient.get(`/words/${wordId}`);
  return response.data;
}

/**
 * 获取词书列表
 */
export async function getWordBooks(params: GetWordBooksParams = {}): Promise<PaginatedResponse<WordBook>> {
  const response = await apiClient.get('/words/books', { params });
  return response.data;
}

/**
 * 创建词书
 */
export async function createWordBook(data: CreateWordBookData): Promise<WordBook> {
  const response = await apiClient.post('/words/books', data);
  return response.data;
}

/**
 * 获取词书详情
 */
export async function getWordBook(bookId: number): Promise<WordBookDetail> {
  const response = await apiClient.get(`/words/books/${bookId}`);
  return response.data;
}

/**
 * 删除词书
 */
export async function deleteWordBook(bookId: number): Promise<MessageResponse> {
  const response = await apiClient.delete(`/words/books/${bookId}`);
  return response.data;
}

/**
 * 向词书添加词汇
 */
export async function addWordToBook(
  bookId: number,
  wordId: number,
  order?: number
): Promise<MessageResponse> {
  const response = await apiClient.post(`/words/books/${bookId}/words`, null, {
    params: { word_id: wordId, order: order ?? 0 },
  });
  return response.data;
}

/**
 * 获取标签列表
 */
export async function getTags(): Promise<WordTag[]> {
  const response = await apiClient.get('/words/tags');
  return response.data;
}

// ============ 用户词书相关 ============

/**
 * 获取我的词书列表
 */
export async function getMyWordBooks(): Promise<UserWordBook[]> {
  const response = await apiClient.get('/words/my/books');
  return response.data;
}

/**
 * 添加词书到我的学习列表
 */
export async function addMyWordBook(data: AddUserWordBookData): Promise<UserWordBook> {
  const response = await apiClient.post('/words/my/books', data);
  return response.data;
}

/**
 * 从我的学习列表移除词书
 */
export async function removeMyWordBook(bookId: number): Promise<MessageResponse> {
  const response = await apiClient.delete(`/words/my/books/${bookId}`);
  return response.data;
}
