"""ElevenLabs TTS provider implementation."""
from typing import AsyncIterator

import httpx
from app.config import get_settings
from app.domain.interfaces.tts_provider import TextToSpeechProvider, TTSResult

settings = get_settings()


class ElevenLabsProvider(TextToSpeechProvider):
    """ElevenLabs streaming TTS — primary text-to-speech provider."""

    def __init__(self) -> None:
        self._client: httpx.AsyncClient | None = None
        self._voice_id = "EXAVITQu4vr4xnSDxMaL"  # "Sarah" — warm, natural voice

    @property
    def client(self) -> httpx.AsyncClient:
        if self._client is None:
            self._client = httpx.AsyncClient(
                base_url=f"https://api.elevenlabs.io/v1",
                headers={
                    "xi-api-key": settings.ELEVENLABS_API_KEY,
                    "Accept": "audio/mpeg",
                },
                timeout=30.0,
            )
        return self._client

    async def synthesize_stream(
        self, text: str, voice_id: str = "default"
    ) -> AsyncIterator[TTSResult]:
        vid = self._voice_id if voice_id == "default" else voice_id
        url = f"/text-to-speech/{vid}/stream"

        body = {
            "text": text,
            "model_id": "eleven_flash_v2_5",
            "voice_settings": {
                "stability": 0.5,
                "similarity_boost": 0.75,
            },
        }

        response = await self.client.send(
            self.client.build_request("POST", url, json=body),
            stream=True,
        )

        async for chunk in response.aiter_bytes(chunk_size=4096):
            yield TTSResult(audio_chunk=chunk, is_final=False)

        yield TTSResult(audio_chunk=b"", is_final=True)

    async def synthesize(self, text: str, voice_id: str = "default") -> bytes:
        vid = self._voice_id if voice_id == "default" else voice_id
        url = f"/text-to-speech/{vid}"

        body = {
            "text": text,
            "model_id": "eleven_flash_v2_5",
            "voice_settings": {
                "stability": 0.5,
                "similarity_boost": 0.75,
            },
        }

        response = await self.client.post(url, json=body)
        return response.content
