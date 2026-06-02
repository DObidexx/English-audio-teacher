// ============================================================
// 对话核心类型 — 前后端共享类型定义
// ============================================================

/** 对话状态枚举 */
export type DialogueStatus =
  | "IDLE"
  | "PREPARING"
  | "LISTENING"
  | "PROCESSING"
  | "SPEAKING"
  | "ENDED";

/** 消息角色 */
export type MessageRole = "user" | "assistant" | "system";

/** CEFR等级 */
export type CefrLevel = "A1" | "A2" | "B1" | "B2" | "C1" | "C2";

/** 语法纠错类型 */
export type CorrectionType =
  | "grammar"
  | "pronunciation_hint"
  | "word_choice"
  | "fluency";

/** 单个纠错项 */
export interface Correction {
  original: string;
  type: CorrectionType;
  correction: string;
  explanationCn: string;
}

/** 单条消息 */
export interface Message {
  id: string;
  conversationId: string;
  role: MessageRole;
  content: string;
  translation?: string;
  corrections?: Correction[];
  audioUrl?: string;
  audioDuration?: number;
  latency?: {
    sttMs: number;
    llmMs: number;
    ttsMs: number;
  };
  sequenceNum: number;
  createdAt: string;
}

/** 场景定义 */
export interface Scenario {
  id: string;
  title: string;
  titleCn: string;
  category: ScenarioCategory;
  cefrLevel: CefrLevel;
  aiRoleDesc: string;
  userRoleDesc?: string;
  setting: ScenarioSetting;
  openingLine: string;
  suggestedTopics: string[];
  isPremium: boolean;
  usageCount: number;
  avgRating: number;
}

export type ScenarioCategory =
  | "daily"
  | "business"
  | "travel"
  | "interview"
  | "academic";

export interface ScenarioSetting {
  location: string;
  time: string;
  atmosphere: string;
}

/** 对话会话 */
export interface Conversation {
  id: string;
  userId: string;
  scenarioId?: string;
  title: string;
  status: "active" | "completed" | "abandoned";
  durationSeconds: number;
  messageCount: number;
  startedAt: string;
  endedAt?: string;
}

/** 发音评分明细 */
export interface PronunciationScore {
  phoneme: string;
  word: string;
  score: number;
  accuracyScore: number;
  nativeLanguageInfluence: string;
  suggestedPractice: string;
}

/** 综合评估 */
export interface Assessment {
  id: string;
  userId: string;
  conversationId?: string;
  totalScore: number;
  fluencyScore: number;
  pronunciationScore: number;
  vocabularyScore: number;
  grammarScore: number;
  completionScore: number;
  pronunciationDetails?: PronunciationScore[];
  completedAt: string;
}
