// ============================================================
// 用户相关类型
// ============================================================

import type { CefrLevel } from "./dialogue";

export interface User {
  id: string;
  phone?: string;
  email?: string;
  displayName: string;
  avatarUrl?: string;
  cefrLevel: CefrLevel;
  nativeLanguage: string;
  learningGoal: LearningGoal;
  dailyTargetMin: number;
  isActive: boolean;
  createdAt: string;
}

export type LearningGoal =
  | "daily_communication"
  | "business"
  | "exam"
  | "travel"
  | "academic";

export interface UserProgress {
  totalConversations: number;
  totalDurationMin: number;
  totalWords: number;
  streakDays: number;
  longestStreak: number;
  levelProgress: number; // 0-100 升级进度
  lastActiveDate: string;
}

export interface LoginRequest {
  phone?: string;
  email?: string;
  password: string;
}

export interface RegisterRequest {
  phone?: string;
  email?: string;
  password: string;
  displayName: string;
  nativeLanguage?: string;
  learningGoal?: LearningGoal;
}

export interface AuthTokens {
  accessToken: string;
  refreshToken: string;
  expiresIn: number;
}
