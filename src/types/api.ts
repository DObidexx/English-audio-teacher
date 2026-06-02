// ============================================================
// API 通用类型
// ============================================================

/** 统一分页格式 */
export interface PaginatedResponse<T> {
  items: T[];
  total: number;
  page: number;
  limit: number;
}

/** 通用API响应 */
export interface ApiResponse<T> {
  success: boolean;
  data: T;
  error?: {
    code: string;
    message: string;
    details?: unknown;
  };
}

/** WebSocket消息类型 */
export type WsClientMessageType =
  | "start_session"
  | "audio_chunk"
  | "stop_speaking"
  | "end_session"
  | "ping";

export type WsServerMessageType =
  | "session_created"
  | "transcript"
  | "ai_response"
  | "correction"
  | "audio_ready"
  | "session_status"
  | "error";

/** WebSocket客户端消息 */
export interface WsClientMessage {
  type: WsClientMessageType;
  payload: Record<string, unknown>;
  timestamp: number;
}

/** WebSocket服务端消息 */
export interface WsServerMessage {
  type: WsServerMessageType;
  payload: {
    text?: string;
    corrections?: import("./dialogue").Correction[];
    audioUrl?: string;
    sessionStatus?: string;
    message?: string;
    code?: string;
    [key: string]: unknown;
  };
  timestamp: number;
  sessionId: string;
}
