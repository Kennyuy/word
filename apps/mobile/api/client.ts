import axios, { AxiosInstance, AxiosError, InternalAxiosRequestConfig } from 'axios';
import AsyncStorage from '@react-native-async-storage/async-storage';

const API_BASE_URL = process.env.EXPO_PUBLIC_API_URL || 'http://localhost:8000';

// Token 存储 key
const TOKEN_KEY = 'auth_token';
const REFRESH_TOKEN_KEY = 'refresh_token';

// 重试配置
const MAX_RETRIES = 3;
const RETRY_DELAY = 1000;

// 创建 axios 实例
const client: AxiosInstance = axios.create({
  baseURL: API_BASE_URL,
  timeout: 15000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Token 管理
let authToken: string | null = null;
let refreshToken: string | null = null;
let isRefreshing = false;
let refreshSubscribers: ((token: string) => void)[] = [];

// 初始化 Token（应用启动时调用）
export async function initializeTokens() {
  try {
    authToken = await AsyncStorage.getItem(TOKEN_KEY);
    refreshToken = await AsyncStorage.getItem(REFRESH_TOKEN_KEY);
  } catch (error) {
    console.error('Failed to initialize tokens:', error);
  }
}

// 保存 Token
export async function saveTokens(access: string, refresh: string) {
  authToken = access;
  refreshToken = refresh;
  await AsyncStorage.multiSet([
    [TOKEN_KEY, access],
    [REFRESH_TOKEN_KEY, refresh],
  ]);
}

// 清除 Token
export async function clearTokens() {
  authToken = null;
  refreshToken = null;
  await AsyncStorage.multiRemove([TOKEN_KEY, REFRESH_TOKEN_KEY]);
}

// 获取当前 Token
export function getAuthToken() {
  return authToken;
}

// 订阅 Token 刷新
function subscribeTokenRefresh(callback: (token: string) => void) {
  refreshSubscribers.push(callback);
}

// 通知所有订阅者
function onTokenRefreshed(token: string) {
  refreshSubscribers.forEach((callback) => callback(token));
  refreshSubscribers = [];
}

// 刷新 Token
async function refreshAccessToken(): Promise<string | null> {
  if (!refreshToken) return null;

  try {
    const response = await axios.post(`${API_BASE_URL}/api/auth/refresh`, {
      refresh_token: refreshToken,
    });

    const { access_token, refresh_token: newRefreshToken } = response.data;
    await saveTokens(access_token, newRefreshToken);
    return access_token;
  } catch (error) {
    await clearTokens();
    return null;
  }
}

// 请求拦截器
client.interceptors.request.use(
  async (config: InternalAxiosRequestConfig) => {
    if (authToken && config.headers) {
      config.headers.Authorization = `Bearer ${authToken}`;
    }
    return config;
  },
  (error: AxiosError) => {
    return Promise.reject(error);
  }
);

// 响应拦截器
client.interceptors.response.use(
  (response) => response,
  async (error: AxiosError) => {
    const originalRequest = error.config as InternalAxiosRequestConfig & { _retry?: number };

    // 401 错误处理 - Token 刷新
    if (error.response?.status === 401 && !originalRequest._retry) {
      if (isRefreshing) {
        // 等待 Token 刷新完成
        return new Promise((resolve) => {
          subscribeTokenRefresh((token: string) => {
            originalRequest.headers.Authorization = `Bearer ${token}`;
            resolve(client(originalRequest));
          });
        });
      }

      isRefreshing = true;
      originalRequest._retry = true;

      try {
        const newToken = await refreshAccessToken();
        if (newToken) {
          onTokenRefreshed(newToken);
          originalRequest.headers.Authorization = `Bearer ${newToken}`;
          return client(originalRequest);
        }
      } finally {
        isRefreshing = false;
      }
    }

    // 网络错误重试
    if (!error.response && originalRequest._retry !== MAX_RETRIES) {
      originalRequest._retry = (originalRequest._retry || 0) + 1;
      await new Promise((resolve) => setTimeout(resolve, RETRY_DELAY * originalRequest._retry!));
      return client(originalRequest);
    }

    return Promise.reject(error);
  }
);

// 错误处理工具函数
export function getErrorMessage(error: unknown): string {
  if (axios.isAxiosError(error)) {
    if (error.response) {
      // 服务器返回错误
      const data = error.response.data as { message?: string; detail?: string };
      return data.message || data.detail || `请求失败 (${error.response.status})`;
    } else if (error.request) {
      // 请求发送但没有收到响应
      return '网络连接失败，请检查网络设置';
    }
    return error.message;
  }
  return '发生未知错误';
}

// 请求缓存装饰器
const cache = new Map<string, { data: unknown; timestamp: number }>();
const CACHE_DURATION = 5 * 60 * 1000; // 5分钟

export async function cachedGet<T>(url: string, params?: object): Promise<T> {
  const cacheKey = `${url}:${JSON.stringify(params || {})}`;
  const cached = cache.get(cacheKey);

  if (cached && Date.now() - cached.timestamp < CACHE_DURATION) {
    return cached.data as T;
  }

  const response = await client.get<T>(url, { params });
  cache.set(cacheKey, { data: response.data, timestamp: Date.now() });
  return response.data;
}

// 清除缓存
export function clearCache() {
  cache.clear();
}

export default client;