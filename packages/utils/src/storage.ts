/**
 * 存储相关工具函数
 */

/**
 * 安全的 localStorage 操作
 */
export const storage = {
  get<T>(key: string, defaultValue: T): T {
    try {
      const item = localStorage.getItem(key);
      return item ? JSON.parse(item) : defaultValue;
    } catch {
      return defaultValue;
    }
  },

  set<T>(key: string, value: T): void {
    try {
      localStorage.setItem(key, JSON.stringify(value));
    } catch {
      console.error(`Failed to save ${key} to localStorage`);
    }
  },

  remove(key: string): void {
    try {
      localStorage.removeItem(key);
    } catch {
      console.error(`Failed to remove ${key} from localStorage`);
    }
  },

  clear(): void {
    try {
      localStorage.clear();
    } catch {
      console.error('Failed to clear localStorage');
    }
  },
};

/**
 * Storage keys 常量
 */
export const STORAGE_KEYS = {
  AUTH_TOKEN: 'abandon_auth_token',
  REFRESH_TOKEN: 'abandon_refresh_token',
  USER_SETTINGS: 'abandon_user_settings',
  THEME: 'abandon_theme',
  LAST_SYNC: 'abandon_last_sync',
} as const;