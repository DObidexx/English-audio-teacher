"use client";

import { useRef, useCallback, useEffect, useState } from "react";
import type { WsServerMessage } from "@/types/api";

const WS_BASE =
  process.env.NEXT_PUBLIC_WS_URL || "ws://localhost:8000/ws/dialogue";

interface UseWebSocketOptions {
  token?: string;
  onMessage: (msg: WsServerMessage) => void;
  onError?: (err: Event) => void;
  onClose?: () => void;
  heartbeatInterval?: number;
  maxReconnectDelay?: number;
}

export function useWebSocket({
  token,
  onMessage,
  onError,
  onClose,
  heartbeatInterval = 15000,
  maxReconnectDelay = 30000,
}: UseWebSocketOptions) {
  const wsRef = useRef<WebSocket | null>(null);
  const reconnectAttemptRef = useRef(0);
  const heartbeatRef = useRef<ReturnType<typeof setInterval> | null>(null);
  const [connectionState, setConnectionState] = useState<
    "connecting" | "open" | "closed"
  >("closed");

  const connect = useCallback(() => {
    const url = token ? `${WS_BASE}?token=${token}` : WS_BASE;
    const socket = new WebSocket(url);
    wsRef.current = socket;
    setConnectionState("connecting");

    socket.onopen = () => {
      setConnectionState("open");
      reconnectAttemptRef.current = 0;

      // Start heartbeat
      heartbeatRef.current = setInterval(() => {
        if (socket.readyState === WebSocket.OPEN) {
          socket.send(JSON.stringify({ type: "ping", payload: {}, timestamp: Date.now() }));
        }
      }, heartbeatInterval);
    };

    socket.onmessage = (event) => {
      try {
        const msg: WsServerMessage = JSON.parse(event.data);
        onMessage(msg);
      } catch {
        // Ignore non-JSON messages
      }
    };

    socket.onerror = (err) => {
      onError?.(err);
    };

    socket.onclose = () => {
      setConnectionState("closed");
      if (heartbeatRef.current) clearInterval(heartbeatRef.current);

      // Exponential backoff reconnect
      const delay = Math.min(
        1000 * Math.pow(2, reconnectAttemptRef.current),
        maxReconnectDelay
      );
      reconnectAttemptRef.current++;

      setTimeout(() => {
        connect();
      }, delay);

      onClose?.();
    };
  }, [token, onMessage, onError, onClose, heartbeatInterval, maxReconnectDelay]);

  const send = useCallback(
    (type: string, payload: Record<string, unknown> = {}) => {
      const socket = wsRef.current;
      if (socket?.readyState === WebSocket.OPEN) {
        socket.send(
          JSON.stringify({ type, payload, timestamp: Date.now() })
        );
      }
    },
    []
  );

  const disconnect = useCallback(() => {
    if (heartbeatRef.current) clearInterval(heartbeatRef.current);
    reconnectAttemptRef.current = Infinity; // prevent reconnection
    wsRef.current?.close(1000, "Client disconnect");
  }, []);

  useEffect(() => {
    return () => {
      if (heartbeatRef.current) clearInterval(heartbeatRef.current);
      wsRef.current?.close(1000, "Component unmount");
    };
  }, []);

  return { connect, disconnect, send, connectionState };
}
