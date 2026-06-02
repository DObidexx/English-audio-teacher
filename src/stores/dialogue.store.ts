"use client";

import { create } from "zustand";
import type {
  DialogueStatus,
  Message,
  Correction,
  Scenario,
} from "@/types/dialogue";

interface DialogueState {
  // ---- 会话状态 ----
  status: DialogueStatus;
  sessionId: string | null;
  conversationId: string | null;
  scenario: Scenario | null;

  // ---- 消息 ----
  messages: Message[];

  // ---- 流式中间态 ----
  currentTranscript: string;
  currentAIText: string;
  currentCorrections: Correction[];

  // ---- 音频控制 ----
  isMuted: boolean;
  isRecording: boolean;

  // ---- 延迟统计 ----
  latency: {
    sttMs: number;
    llmMs: number;
    ttsMs: number;
  };

  // ---- 网络 ----
  networkQuality: "good" | "poor" | "disconnected";

  // ---- Actions ----
  setStatus: (status: DialogueStatus) => void;
  setSessionId: (id: string) => void;
  setScenario: (scenario: Scenario) => void;
  setConversationId: (id: string) => void;

  addMessage: (msg: Message) => void;
  updateLastAssistantMessage: (content: string) => void;

  setTranscript: (text: string) => void;
  appendTranscript: (chunk: string) => void;
  clearTranscript: () => void;

  setAIText: (text: string) => void;
  appendAIText: (chunk: string) => void;
  clearAIText: () => void;

  setCorrections: (corrections: Correction[]) => void;

  setIsRecording: (v: boolean) => void;
  setIsMuted: (v: boolean) => void;

  setLatency: (key: keyof DialogueState["latency"], ms: number) => void;

  setNetworkQuality: (q: "good" | "poor" | "disconnected") => void;

  reset: () => void;
}

const initialState = {
  status: "IDLE" as DialogueStatus,
  sessionId: null,
  conversationId: null,
  scenario: null,
  messages: [],
  currentTranscript: "",
  currentAIText: "",
  currentCorrections: [],
  isMuted: false,
  isRecording: false,
  latency: { sttMs: 0, llmMs: 0, ttsMs: 0 },
  networkQuality: "good" as const,
};

export const useDialogueStore = create<DialogueState>((set) => ({
  ...initialState,

  setStatus: (status) => set({ status }),
  setSessionId: (sessionId) => set({ sessionId }),
  setScenario: (scenario) => set({ scenario }),
  setConversationId: (conversationId) => set({ conversationId }),

  addMessage: (msg) =>
    set((s) => ({ messages: [...s.messages, msg] })),
  updateLastAssistantMessage: (content) =>
    set((s) => {
      const msgs = [...s.messages];
      const lastIdx = msgs.length - 1;
      if (lastIdx >= 0 && msgs[lastIdx].role === "assistant") {
        msgs[lastIdx] = { ...msgs[lastIdx], content };
      }
      return { messages: msgs };
    }),

  setTranscript: (currentTranscript) => set({ currentTranscript }),
  appendTranscript: (chunk) =>
    set((s) => ({ currentTranscript: s.currentTranscript + chunk })),
  clearTranscript: () => set({ currentTranscript: "" }),

  setAIText: (currentAIText) => set({ currentAIText }),
  appendAIText: (chunk) =>
    set((s) => ({ currentAIText: s.currentAIText + chunk })),
  clearAIText: () => set({ currentAIText: "", currentCorrections: [] }),

  setCorrections: (currentCorrections) => set({ currentCorrections }),

  setIsRecording: (isRecording) => set({ isRecording }),
  setIsMuted: (isMuted) => set({ isMuted }),

  setLatency: (key, ms) =>
    set((s) => ({ latency: { ...s.latency, [key]: ms } })),

  setNetworkQuality: (networkQuality) => set({ networkQuality }),

  reset: () => set(initialState),
}));
