"""Claude (Anthropic) LLM provider implementation."""
import json
import time
from typing import AsyncIterator

import httpx
from app.config import get_settings
from app.domain.interfaces.llm_provider import (
    DialogueContext,
    LLMProvider,
    LLMResponse,
)

settings = get_settings()


class ClaudeProvider(LLMProvider):
    """Anthropic Claude LLM provider — primary LLM for dialogue generation."""

    def __init__(self) -> None:
        self._client: httpx.AsyncClient | None = None
        self._model = settings.LLM_MODEL
        self._max_tokens = settings.LLM_MAX_TOKENS
        self._temperature = settings.LLM_TEMPERATURE

    @property
    def client(self) -> httpx.AsyncClient:
        if self._client is None:
            self._client = httpx.AsyncClient(
                base_url="https://api.anthropic.com/v1",
                headers={
                    "x-api-key": settings.ANTHROPIC_API_KEY,
                    "anthropic-version": "2023-06-01",
                    "Content-Type": "application/json",
                },
                timeout=30.0,
            )
        return self._client

    async def generate_response(
        self, context: DialogueContext, stream: bool = True
    ) -> AsyncIterator[LLMResponse]:
        start = time.monotonic()

        system_prompt = context.to_system_prompt()
        messages = self._format_messages(context)

        body = {
            "model": self._model,
            "max_tokens": self._max_tokens,
            "temperature": self._temperature,
            "system": system_prompt,
            "messages": messages,
        }

        if stream:
            body["stream"] = True
            response = await self.client.send(
                self.client.build_request("POST", "/messages", json=body),
                stream=True,
            )
            collected_text = ""
            collected_json = {}
            async for line in response.aiter_lines():
                if line.startswith("data: "):
                    data = line[6:]
                    if data == "[DONE]":
                        break
                    try:
                        chunk = json.loads(data)
                        if chunk.get("type") == "content_block_delta":
                            delta = chunk.get("delta", {})
                            if "text" in delta:
                                collected_text += delta["text"]
                        elif chunk.get("type") == "message_stop":
                            collected_text = chunk.get("message", {}).get("content", [{}])[0].get("text", collected_text)
                    except json.JSONDecodeError:
                        continue

                # Try to parse JSON from collected text
                parsed = self._parse_structured_response(collected_text)
                yield LLMResponse(
                    text=parsed.get("reply", collected_text),
                    tokens_used=0,
                    latency_ms=(time.monotonic() - start) * 1000,
                    corrections=parsed.get("corrections", []),
                    metadata=parsed,
                )
        else:
            response = await self.client.post("/messages", json=body)
            data = response.json()
            content = data.get("content", [{}])[0].get("text", "")
            parsed = self._parse_structured_response(content)
            yield LLMResponse(
                text=parsed.get("reply", content),
                tokens_used=data.get("usage", {}).get("output_tokens", 0),
                latency_ms=(time.monotonic() - start) * 1000,
                corrections=parsed.get("corrections", []),
                metadata=parsed,
            )

    async def generate_correction(
        self, user_text: str, context: DialogueContext
    ) -> list[dict]:
        system_prompt = (
            "You are an English teacher. Analyze the student's text for errors. "
            "Return a JSON array of corrections: "
            '[{"original": "...", "type": "grammar|word_choice|pronunciation_hint", '
            '"correction": "...", "explanation_cn": "简要中文解释"}]'
        )
        body = {
            "model": self._model,
            "max_tokens": 512,
            "temperature": 0.3,
            "system": system_prompt,
            "messages": [{"role": "user", "content": user_text}],
        }
        response = await self.client.post("/messages", json=body)
        data = response.json()
        content = data.get("content", [{}])[0].get("text", "[]")
        try:
            return json.loads(content)
        except json.JSONDecodeError:
            return []

    def _format_messages(self, context: DialogueContext) -> list[dict]:
        formatted = []
        for msg in context.messages[-settings.MAX_DIALOGUE_CONTEXT * 2 :]:
            formatted.append({
                "role": msg.get("role", "user"),
                "content": msg.get("content", ""),
            })
        return formatted

    def _parse_structured_response(self, raw_text: str) -> dict:
        """Attempt to extract JSON from the LLM response."""
        text = raw_text.strip()
        # Try direct JSON
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            pass
        # Try to find JSON in markdown code block
        if "```json" in text:
            try:
                start = text.index("```json") + 7
                end = text.index("```", start)
                return json.loads(text[start:end].strip())
            except (ValueError, json.JSONDecodeError):
                pass
        # Fallback: treat entire text as reply
        return {"reply": text, "corrections": []}


class ClaudeDialogueManager:
    """
    Orchestrates a full conversation turn using Claude as the LLM.
    This is the Phase-1 SimpleManager; Phase-4 replaces this with AgentOrchestrator.
    """

    def __init__(self, stt_provider, tts_provider, assessment_provider=None):
        self.llm = ClaudeProvider()
        self.stt = stt_provider
        self.tts = tts_provider
        self.assessment = assessment_provider

    async def process_turn(
        self, user_text: str, session: dict
    ) -> AsyncIterator[dict]:
        # Build context
        context = DialogueContext(
            messages=session.get("messages", []),
            scenario=session.get("scenario"),
            user_profile=session.get("user_profile"),
            correction_history=session.get("correction_history", []),
            session_id=session.get("session_id", ""),
        )

        # Yield transcript
        yield {"type": "transcript", "text": user_text}

        # LLM generation
        async for response in self.llm.generate_response(context, stream=False):
            yield {
                "type": "ai_response",
                "text": response.text,
                "corrections": response.corrections,
            }

            # TTS
            if response.text.strip():
                try:
                    audio_bytes = await self.tts.synthesize(response.text)
                    yield {
                        "type": "audio_ready",
                        "audio_data": audio_bytes,
                        "format": "mp3",
                    }
                except Exception:
                    yield {"type": "audio_ready", "error": "TTS synthesis failed"}

            yield {
                "type": "turn_complete",
                "metadata": {
                    "tokens_used": response.tokens_used,
                    "latency_ms": response.latency_ms,
                },
            }
