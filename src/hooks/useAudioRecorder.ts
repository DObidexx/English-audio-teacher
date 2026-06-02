"use client";

import { useRef, useState, useCallback } from "react";

interface UseAudioRecorderOptions {
  onAudioChunk: (chunk: ArrayBuffer) => void;
  sampleRate?: number;
  mimeType?: string;
}

export function useAudioRecorder({
  onAudioChunk,
  sampleRate = 16000,
  mimeType = "audio/webm;codecs=opus",
}: UseAudioRecorderOptions) {
  const mediaRecorderRef = useRef<MediaRecorder | null>(null);
  const streamRef = useRef<MediaStream | null>(null);
  const [isRecording, setIsRecording] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const startRecording = useCallback(async () => {
    try {
      setError(null);
      const stream = await navigator.mediaDevices.getUserMedia({
        audio: {
          sampleRate,
          channelCount: 1,
          echoCancellation: true,
          noiseSuppression: true,
        },
      });
      streamRef.current = stream;

      const recorder = new MediaRecorder(stream, {
        mimeType: MediaRecorder.isTypeSupported(mimeType)
          ? mimeType
          : "audio/webm",
      });
      mediaRecorderRef.current = recorder;

      recorder.ondataavailable = async (event) => {
        if (event.data.size > 0) {
          const buffer = await event.data.arrayBuffer();
          onAudioChunk(buffer);
        }
      };

      recorder.start(250); // emit chunk every 250ms for streaming
      setIsRecording(true);
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Microphone access denied"
      );
    }
  }, [sampleRate, mimeType, onAudioChunk]);

  const stopRecording = useCallback(() => {
    const recorder = mediaRecorderRef.current;
    const stream = streamRef.current;

    if (recorder && recorder.state !== "inactive") {
      recorder.stop();
    }
    stream?.getTracks().forEach((track) => track.stop());

    mediaRecorderRef.current = null;
    streamRef.current = null;
    setIsRecording(false);
  }, []);

  return { isRecording, error, startRecording, stopRecording };
}
