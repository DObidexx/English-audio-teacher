"use client";

import { useEffect, useRef, useCallback, useState } from "react";
import { useParams, useRouter } from "next/navigation";
import { useDialogueStore } from "@/stores/dialogue.store";
import { useWebSocket } from "@/hooks/useWebSocket";
import { VoiceWaveform } from "@/components/dialogue/VoiceWaveform";
import { CorrectionOverlay } from "@/components/dialogue/CorrectionOverlay";
import { Button } from "@/components/ui/button";
import {
  Mic,
  MicOff,
  PhoneOff,
  Volume2,
  VolumeX,
  AlertCircle,
} from "lucide-react";
import type { WsServerMessage, WsClientMessage } from "@/types/api";
import type { Message, Correction } from "@/types/dialogue";
import { cn, formatDuration } from "@/lib/utils/cn";

type TabView = "chat" | "corrections";

export default function PracticePage() {
  const params = useParams<{ id: string }>();
  const router = useRouter();
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const [elapsed, setElapsed] = useState(0);
  const [activeTab, setActiveTab] = useState<TabView>("chat");
  const timerRef = useRef<ReturnType<typeof setInterval> | null>(null);

  const {
    status,
    messages,
    currentTranscript,
    currentAIText,
    currentCorrections,
    isRecording,
    isMuted,
    latency,
    setStatus,
    addMessage,
    updateLastAssistantMessage,
    setTranscript,
    clearTranscript,
    setAIText,
    appendAIText,
    clearAIText,
    setCorrections,
    setIsRecording,
    setIsMuted,
    setLatency,
    setNetworkQuality,
    reset,
  } = useDialogueStore();

  // ---- WebSocket ----
  const handleWsMessage = useCallback(
    (msg: WsServerMessage) => {
      switch (msg.type) {
        case "session_created":
          setStatus("IDLE");
          break;

        case "transcript":
          setTranscript(msg.payload.text || "");
          break;

        case "ai_response":
          if (status !== "SPEAKING") setStatus("SPEAKING");
          appendAIText(msg.payload.text || "");
          break;

        case "correction":
          if (msg.payload.corrections) {
            setCorrections(msg.payload.corrections as Correction[]);
          }
          break;

        case "audio_ready":
          // Audio URL will be played by audio player
          break;

        case "session_status":
          setStatus(
            msg.payload.sessionStatus === "ended" ? "ENDED" : status
          );
          break;

        case "error":
          console.error("WS error:", msg.payload);
          break;
      }
    },
    [status, setStatus, setTranscript, appendAIText, setCorrections]
  );

  const ws = useWebSocket({
    onMessage: handleWsMessage,
    onError: () => setNetworkQuality("poor"),
    onClose: () => setNetworkQuality("disconnected"),
  });

  // ---- Session lifecycle ----
  useEffect(() => {
    setStatus("PREPARING");
    ws.connect();

    // Start session timer
    timerRef.current = setInterval(() => {
      setElapsed((e) => e + 1);
    }, 1000);

    return () => {
      if (timerRef.current) clearInterval(timerRef.current);
      ws.disconnect();
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  // ---- Auto-scroll ----
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, currentAIText]);

  // ---- Recording ----
  const startRecording = useCallback(async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({
        audio: { sampleRate: 16000, channelCount: 1 },
      });
      // For a real implementation, you'd use MediaRecorder + WebSocket binary
      ws.send("start_speaking", {});
      setIsRecording(true);
      setStatus("LISTENING");
    } catch {
      // mic access denied
    }
  }, [ws, setIsRecording, setStatus]);

  const stopRecording = useCallback(() => {
    setIsRecording(false);
    setStatus("PROCESSING");
    ws.send("stop_speaking", {});
    // Simulate receiving a response for demo purposes
    setTimeout(() => {
      const userMsg: Message = {
        id: crypto.randomUUID(),
        conversationId: params.id,
        role: "user",
        content: currentTranscript || "Hello, I'd like to practice.",
        corrections: [],
        sequenceNum: messages.length + 1,
        createdAt: new Date().toISOString(),
      };
      addMessage(userMsg);
      clearTranscript();
    }, 500);
  }, [ws, setIsRecording, setStatus, params.id, currentTranscript, messages.length, addMessage, clearTranscript]);

  // ---- End session ----
  const handleEnd = useCallback(() => {
    ws.send("end_session", {});
    setStatus("ENDED");
    ws.disconnect();
    if (timerRef.current) clearInterval(timerRef.current);
  }, [ws, setStatus]);

  if (status === "ENDED") {
    return (
      <div className="flex flex-col items-center justify-center h-full gap-6 p-8">
        <div className="w-20 h-20 rounded-full bg-emerald-100 flex items-center justify-center">
          <span className="text-3xl">🎉</span>
        </div>
        <h2 className="text-xl font-bold">Great practice!</h2>
        <p className="text-zinc-500 text-center">
          You practiced for {formatDuration(elapsed)}.
          <br />
          View your learning report below.
        </p>
        <Button
          onClick={() =>
            router.push(`/practice/report/${params.id}`)
          }
        >
          View Report
        </Button>
        <Button variant="ghost" onClick={() => router.push("/home")}>
          Back to Home
        </Button>
      </div>
    );
  }

  return (
    <div className="flex flex-col h-full max-w-lg mx-auto">
      {/* ---- Header ---- */}
      <div className="flex items-center justify-between px-4 py-3 border-b">
        <div className="flex items-center gap-2">
          <div
            className={cn(
              "w-2.5 h-2.5 rounded-full",
              status === "LISTENING" && "bg-red-500 animate-pulse",
              status === "PROCESSING" && "bg-amber-500 animate-pulse",
              status === "SPEAKING" && "bg-blue-500 animate-pulse",
              status === "IDLE" && "bg-emerald-500",
              status === "PREPARING" && "bg-zinc-300 animate-pulse"
            )}
          />
          <span className="text-sm font-medium text-zinc-600">
            {status === "LISTENING"
              ? "Listening..."
              : status === "PROCESSING"
              ? "Processing..."
              : status === "SPEAKING"
              ? "Speaking..."
              : status === "PREPARING"
              ? "Preparing..."
              : "Ready"}
          </span>
        </div>
        <div className="flex items-center gap-1 text-sm text-zinc-400">
          <span>{formatDuration(elapsed)}</span>
        </div>
        <Button
          variant="ghost"
          size="icon"
          onClick={() => setIsMuted(!isMuted)}
        >
          {isMuted ? <VolumeX size={18} /> : <Volume2 size={18} />}
        </Button>
      </div>

      {/* ---- Messages ---- */}
      <div className="flex-1 overflow-y-auto px-4 py-4 space-y-4">
        {messages.map((msg) => (
          <div
            key={msg.id}
            className={cn(
              "flex",
              msg.role === "user" ? "justify-end" : "justify-start"
            )}
          >
            <div
              className={cn(
                "max-w-[80%] rounded-2xl px-4 py-3",
                msg.role === "user"
                  ? "bg-primary-600 text-white rounded-br-md"
                  : "bg-zinc-100 text-zinc-900 rounded-bl-md"
              )}
            >
              <p className="text-sm leading-relaxed">{msg.content}</p>
              {msg.corrections && msg.corrections.length > 0 && (
                <div className="mt-2 space-y-1">
                  {msg.corrections.map((c, i) => (
                    <div
                      key={i}
                      className="text-[11px] bg-red-100 text-red-700 rounded-lg px-2 py-1"
                    >
                      <span className="line-through">{c.original}</span>
                      {" → "}
                      <span className="font-medium">{c.correction}</span>
                    </div>
                  ))}
                </div>
              )}
            </div>
          </div>
        ))}

        {/* AI streaming text */}
        {currentAIText && status === "SPEAKING" && (
          <div className="flex justify-start">
            <div className="max-w-[80%] rounded-2xl rounded-bl-md bg-zinc-100 px-4 py-3">
              <p className="text-sm leading-relaxed">
                {currentAIText}
                <span className="inline-block w-1.5 h-4 bg-primary-500 ml-0.5 animate-pulse" />
              </p>
            </div>
          </div>
        )}

        {/* Corrections during playback */}
        {currentCorrections.length > 0 && (
          <CorrectionOverlay corrections={currentCorrections} />
        )}

        <div ref={messagesEndRef} />
      </div>

      {/* ---- Transcript bar ---- */}
      {currentTranscript && status === "LISTENING" && (
        <div className="px-4 py-2 bg-zinc-50 border-t">
          <p className="text-sm text-zinc-500 italic">
            &ldquo;{currentTranscript}&rdquo;
          </p>
        </div>
      )}

      {/* ---- Bottom controls ---- */}
      <div className="px-4 py-4 border-t bg-white space-y-3">
        {/* Tab switcher */}
        <div className="flex gap-2 justify-center">
          {(["chat", "corrections"] as const).map((tab) => (
            <button
              key={tab}
              onClick={() => setActiveTab(tab)}
              className={cn(
                "text-xs px-3 py-1 rounded-full font-medium transition-colors",
                activeTab === tab
                  ? "bg-primary-100 text-primary-700"
                  : "text-zinc-400 hover:text-zinc-600"
              )}
            >
              {tab === "chat" ? "Chat" : "Corrections"}
            </button>
          ))}
        </div>

        {/* Action buttons */}
        <div className="flex items-center justify-center gap-4">
          <Button
            variant="outline"
            size="icon"
            className="rounded-full w-12 h-12"
            onClick={handleEnd}
          >
            <PhoneOff size={20} className="text-red-500" />
          </Button>

          <Button
            size="fab"
            className={cn(
              "transition-all duration-300",
              isRecording && "scale-110 ring-4 ring-primary-300"
            )}
            onMouseDown={startRecording}
            onMouseUp={stopRecording}
            onTouchStart={startRecording}
            onTouchEnd={stopRecording}
          >
            {isRecording ? (
              <VoiceWaveform isActive variant="user" />
            ) : (
              <Mic size={24} />
            )}
          </Button>
        </div>

        <p className="text-center text-[11px] text-zinc-400">
          Press & hold to speak, release to send
        </p>
      </div>
    </div>
  );
}
