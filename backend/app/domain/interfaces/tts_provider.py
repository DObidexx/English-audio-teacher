"""Text-to-Speech provider interface."""
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import AsyncIterator


@dataclass
class TTSResult:
    audio_chunk: bytes
    is_final: bool = True
    latency_ms: float = 0.0
    format: str = "mp3"


class TextToSpeechProvider(ABC):
    """
    TTS Provider — primary: ElevenLabs (streaming), fallback: Azure / OpenAI.
    """

    @abstractmethod
    async def synthesize_stream(
        self, text: str, voice_id: str = "default"
    ) -> AsyncIterator[TTSResult]:
        """Stream text → stream audio chunks (for low-latency playback)."""
        ...

    @abstractmethod
    async def synthesize(self, text: str, voice_id: str = "default") -> bytes:
        """Synthesize complete text → single audio buffer."""
        ...
