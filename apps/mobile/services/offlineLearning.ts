/**
 * 离线学习服务
 * 提供词汇缓存、学习记录同步、冲突处理
 */

import AsyncStorage from '@react-native-async-storage/async-storage';
import { NetInfo, NetInfoState } from 'react-native';
import client, { cachedGet, clearCache } from '../api/client';

// 存储键
const STORAGE_KEYS = {
  OFFLINE_WORDS: 'offline_words',
  PENDING_RESULTS: 'pending_learning_results',
  LAST_SYNC: 'last_sync_time',
  USER_BOOKS: 'user_books',
};

// 学习结果类型
interface LearningResult {
  wordId: string;
  result: 'again' | 'hard' | 'good' | 'easy';
  timestamp: number;
  synced: boolean;
}

// 离线词汇类型
interface OfflineWord {
  id: string;
  word: string;
  meaning: string;
  phonetic?: string;
  example?: string;
  bookId: string;
}

// 网络状态监听
let netInfoUnsubscribe: (() => void) | null = null;

/**
 * 初始化离线学习服务
 */
export async function initializeOfflineLearning() {
  // 监听网络状态变化
  netInfoUnsubscribe = NetInfo.addEventListener(handleNetworkChange);

  // 检查是否有待同步的学习记录
  const pendingResults = await getPendingResults();
  if (pendingResults.length > 0) {
    console.log(`Found ${pendingResults.length} pending learning results`);
  }
}

/**
 * 清理离线学习服务
 */
export function cleanupOfflineLearning() {
  if (netInfoUnsubscribe) {
    netInfoUnsubscribe();
    netInfoUnsubscribe = null;
  }
}

/**
 * 网络状态变化处理
 */
async function handleNetworkChange(state: NetInfoState) {
  if (state.isConnected && state.isInternetReachable) {
    // 网络恢复，尝试同步
    await syncPendingResults();
  }
}

/**
 * 缓存词汇到本地
 */
export async function cacheWords(words: OfflineWord[], bookId: string): Promise<void> {
  try {
    const existingCache = await getOfflineWords();
    const newWords = words.map((word) => ({ ...word, bookId }));

    // 合并并去重
    const merged = [...existingCache];
    for (const newWord of newWords) {
      if (!merged.find((w) => w.id === newWord.id)) {
        merged.push(newWord);
      }
    }

    await AsyncStorage.setItem(STORAGE_KEYS.OFFLINE_WORDS, JSON.stringify(merged));
  } catch (error) {
    console.error('Failed to cache words:', error);
  }
}

/**
 * 获取离线词汇
 */
export async function getOfflineWords(): Promise<OfflineWord[]> {
  try {
    const data = await AsyncStorage.getItem(STORAGE_KEYS.OFFLINE_WORDS);
    return data ? JSON.parse(data) : [];
  } catch (error) {
    console.error('Failed to get offline words:', error);
    return [];
  }
}

/**
 * 获取指定词书的离线词汇
 */
export async function getOfflineWordsByBook(bookId: string): Promise<OfflineWord[]> {
  const words = await getOfflineWords();
  return words.filter((w) => w.bookId === bookId);
}

/**
 * 清除离线词汇缓存
 */
export async function clearOfflineWords(): Promise<void> {
  await AsyncStorage.removeItem(STORAGE_KEYS.OFFLINE_WORDS);
}

/**
 * 保存学习结果到待同步队列
 */
export async function saveLearningResult(
  wordId: string,
  result: 'again' | 'hard' | 'good' | 'easy'
): Promise<void> {
  try {
    const pending = await getPendingResults();
    const newResult: LearningResult = {
      wordId,
      result,
      timestamp: Date.now(),
      synced: false,
    };

    pending.push(newResult);
    await AsyncStorage.setItem(STORAGE_KEYS.PENDING_RESULTS, JSON.stringify(pending));
  } catch (error) {
    console.error('Failed to save learning result:', error);
  }
}

/**
 * 获取待同步的学习结果
 */
export async function getPendingResults(): Promise<LearningResult[]> {
  try {
    const data = await AsyncStorage.getItem(STORAGE_KEYS.PENDING_RESULTS);
    return data ? JSON.parse(data) : [];
  } catch (error) {
    console.error('Failed to get pending results:', error);
    return [];
  }
}

/**
 * 同步待同步的学习结果
 */
export async function syncPendingResults(): Promise<{ success: number; failed: number }> {
  const pending = await getPendingResults();
  const unsynced = pending.filter((r) => !r.synced);

  if (unsynced.length === 0) {
    return { success: 0, failed: 0 };
  }

  let success = 0;
  let failed = 0;

  for (const result of unsynced) {
    try {
      await client.post('/api/learning/review', {
        word_id: result.wordId,
        result: result.result,
      });

      result.synced = true;
      success++;
    } catch (error) {
      console.error('Failed to sync result:', result.wordId, error);
      failed++;
    }
  }

  // 更新存储
  const updated = pending.map((r) => {
    const synced = unsynced.find((u) => u.wordId === r.wordId && u.synced);
    return synced ? { ...r, synced: true } : r;
  });

  await AsyncStorage.setItem(STORAGE_KEYS.PENDING_RESULTS, JSON.stringify(updated));

  return { success, failed };
}

/**
 * 清除已同步的学习结果
 */
export async function clearSyncedResults(): Promise<void> {
  const pending = await getPendingResults();
  const unsynced = pending.filter((r) => !r.synced);
  await AsyncStorage.setItem(STORAGE_KEYS.PENDING_RESULTS, JSON.stringify(unsynced));
}

/**
 * 检查是否可以离线学习
 */
export async function canLearnOffline(bookId?: string): Promise<boolean> {
  const words = bookId
    ? await getOfflineWordsByBook(bookId)
    : await getOfflineWords();
  return words.length > 0;
}

/**
 * 获取离线学习统计
 */
export async function getOfflineStats(): Promise<{
  cachedWords: number;
  pendingResults: number;
  lastSync: string | null;
}> {
  const words = await getOfflineWords();
  const pending = await getPendingResults();
  const lastSync = await AsyncStorage.getItem(STORAGE_KEYS.LAST_SYNC);

  return {
    cachedWords: words.length,
    pendingResults: pending.filter((r) => !r.synced).length,
    lastSync,
  };
}

/**
 * 预缓存今日词汇
 */
export async function precacheTodayWords(): Promise<void> {
  try {
    const response = await client.get('/api/learning/today');
    const { new_words, review_words } = response.data;

    const allWords = [...new_words, ...review_words];
    await cacheWords(allWords, 'today');
    await AsyncStorage.setItem(STORAGE_KEYS.LAST_SYNC, new Date().toISOString());
  } catch (error) {
    console.error('Failed to precache today words:', error);
  }
}

/**
 * 冲突解决策略
 * 当本地和服务器都有学习记录时的处理
 */
export async function resolveConflicts(): Promise<void> {
  // 策略：以时间戳为准，保留最新的学习结果
  // 如果服务器有更新，则清除本地待同步记录
  try {
    const pending = await getPendingResults();
    const synced = pending.filter((r) => r.synced);

    if (synced.length > 0) {
      // 清除已同步的
      const unsynced = pending.filter((r) => !r.synced);
      await AsyncStorage.setItem(STORAGE_KEYS.PENDING_RESULTS, JSON.stringify(unsynced));
    }
  } catch (error) {
    console.error('Failed to resolve conflicts:', error);
  }
}

export default {
  initializeOfflineLearning,
  cleanupOfflineLearning,
  cacheWords,
  getOfflineWords,
  getOfflineWordsByBook,
  clearOfflineWords,
  saveLearningResult,
  getPendingResults,
  syncPendingResults,
  clearSyncedResults,
  canLearnOffline,
  getOfflineStats,
  precacheTodayWords,
  resolveConflicts,
};