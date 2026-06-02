"use client";

import { useRef, useState, useCallback } from "react";

export function useAudioPlayer() {
  const audioCtxRef = useRef<AudioContext | null>(null);
  const sourceRef = useRef<AudioBufferSourceNode | null>(null);
  const [isPlaying, setIsPlaying] = useState(false);

  const getContext = useCallback(() => {
    if (!audioCtxRef.current) {
      audioCtxRef.current = new AudioContext({ sampleRate: 48000 });
    }
    return audioCtxRef.current;
  }, []);

  /** Play audio buffer directly from PCM data */
  const playAudioBuffer = useCallback(async (buffer: ArrayBuffer) => {
    const ctx = getContext();
    if (ctx.state === "suspended") await ctx.resume();

    // Stop any previous source
    sourceRef.current?.stop();
    sourceRef.current?.disconnect();

    const audioBuffer = await ctx.decodeAudioData(buffer.slice(0));
    const source = ctx.createBufferSource();
    source.buffer = audioBuffer;
    source.connect(ctx.destination);
    source.onended = () => setIsPlaying(false);
    source.start();
    sourceRef.current = source;
    setIsPlaying(true);
  }, [getContext]);

  /** Play audio from URL */
  const playUrl = useCallback(
    async (url: string) => {
      const response = await fetch(url);
      const arrayBuffer = await response.arrayBuffer();
      await playAudioBuffer(arrayBuffer);
    },
    [playAudioBuffer]
  );

  /** Play a base64 encoded audio chunk */
  const playBase64 = useCallback(
    async (base64: string) => {
      const binary = atob(base64);
      const bytes = new Uint8Array(binary.length);
      for (let i = 0; i < binary.length; i++) {
        bytes[i] = binary.charCodeAt(i);
      }
      await playAudioBuffer(bytes.buffer);
    },
    [playAudioBuffer]
  );

  const stop = useCallback(() => {
    if (sourceRef.current) {
      sourceRef.current.stop();
      sourceRef.current.disconnect();
      sourceRef.current = null;
      setIsPlaying(false);
    }
  }, []);

  return { isPlaying, playAudioBuffer, playUrl, playBase64, stop };
}
