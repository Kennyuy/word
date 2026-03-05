/**
 * 用户相关类型定义
 */

/** 用户基础信息 */
export interface User {
  id: string;
  email: string;
  username: string;
  avatar?: string;
  createdAt: string;
  updatedAt: string;
}

/** 用户设置 */
export interface UserSettings {
  userId: string;
  dailyGoal: number;
  notificationEnabled: boolean;
  soundEnabled: boolean;
  darkMode: boolean;
  language: 'zh-CN' | 'en-US';
}

/** 登录请求 */
export interface LoginRequest {
  email: string;
  password: string;
}

/** 注册请求 */
export interface RegisterRequest {
  email: string;
  username: string;
  password: string;
}

/** 认证响应 */
export interface AuthResponse {
  user: User;
  accessToken: string;
  refreshToken: string;
}