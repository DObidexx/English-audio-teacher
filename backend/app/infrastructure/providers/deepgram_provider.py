"""Deepgram STT provider implementation."""
import time
from typing import AsyncIterator

import httpx
from app.config import get_settings
from app.domain.interfaces.stt_provider import SpeechToTextProvider, STTResult

settings = get_settings()


class DeepgramProvider(SpeechToTextProvider):
    """Deepgram streaming STT — primary speech recognition provider."""

    def __init__(self) -> None:
        self._client: httpx.AsyncClient | None = None

    @property
    def client(self) -> httpx.AsyncClient:
        if self._client is None:
            self._client = httpx.AsyncClient(
                base_url="https://api.deepgram.com/v1",
                headers={
                    "Authorization": f"Token {settings.DEEPGRAM_API_KEY}",
                    "Content-Type": "audio/webm",
                },
                timeout=30.0,
            )
        return self._client

    async def transcribe_stream(
        self, audio_chunks: AsyncIterator[bytes], sample_rate: int = 16000
    ) -> AsyncIterator[STTResult]:
        # Deepgram streaming uses WebSocket internally; for REST fallback:
        buffer = bytearray()
        async for chunk in audio_chunks:
            buffer.extend(chunk)

        if not buffer:
            return

        start = time.monotonic()
        params = {
            "model": "nova-2",
            "language": "en",
            "smart_format": "true",
            "interim_results": "false",
        }
        url = f"/listen?{'&'.join(f'{k}={v}' for k, v in params.items())}"

        response = await self.client.post(url, content=bytes(buffer))
        data = response.json()

        transcript = (
            data.get("results", {})
            .get("channels", [{}])[0]
            .get("alternatives", [{}])[0]
            .get("transcript", "")
        )
        confidence = (
            data.get("results", {})
            .get("channels", [{}])[0]
            .get("alternatives", [{}])[0]
            .get("confidence", 0.0)
        )

        yield STTResult(
            text=transcript,
            is_final=True,
            confidence=confidence,
            latency_ms=(time.monotonic() - start) * 1000,
        )

    async def transcribe_file(self, audio_path: str) -> str:
        with open(audio_path, "rb") as f:
            audio_data = f.read()

        params = {
            "model": "nova-2",
            "language": "en",
            "smart_format": "true",
        }
        url = f"/listen?{'&'.join(f'{k}={v}' for k, v in params.items())}"
        response = await self.client.post(url, content=audio_data)
        data = response.json()

        return (
            data.get("results", {})
            .get("channels", [{}])[0]
            .get("alternatives", [{}])[0]
            .get("transcript", "")
        )
