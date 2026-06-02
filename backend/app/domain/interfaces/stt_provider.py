"""Speech-to-Text provider interface."""
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import AsyncIterator, Optional


@dataclass
class STTResult:
    text: str
    is_final: bool
    confidence: float = 0.0
    language: str = "en"
    latency_ms: float = 0.0


class SpeechToTextProvider(ABC):
    """
    STT Provider — primary: Deepgram (streaming), fallback: Azure / Whisper.
    """

    @abstractmethod
    async def transcribe_stream(
        self, audio_chunks: AsyncIterator[bytes], sample_rate: int = 16000
    ) -> AsyncIterator[STTResult]:
        """Stream audio chunks → stream partial transcripts."""
        ...

    @abstractmethod
    async def transcribe_file(self, audio_path: str) -> str:
        """Transcribe a complete audio file (for async assessment)."""
        ...
