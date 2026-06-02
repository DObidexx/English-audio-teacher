"""Dialogue orchestrator — coordinates AI pipeline for one conversation turn.

Phase 1: STT → LLM → TTS sequential pipeline.
Phase 4: Multi-Agent orchestration (TeacherAgent → DialogueAgent → AssessorAgent).
"""
import json
import time
from dataclasses import dataclass, field
from uuid import UUID

from app.domain.interfaces.llm_provider import DialogueContext
from app.infrastructure.providers.factory import (
    create_assessment_provider,
    create_llm_provider,
    create_stt_provider,
    create_tts_provider,
)


@dataclass
class DialogueSession:
    """In-memory session state for one active dialogue."""
    session_id: str
    conversation_id: UUID
    user_id: UUID
    scenario: dict | None = None
    user_profile: dict | None = None
    messages: list[dict] = field(default_factory=list)
    correction_history: list[dict] = field(default_factory=list)
    message_count: int = 0
    is_active: bool = True


class DialogueService:
    """
    Core dialogue orchestration service.

    Phase 1: Coordinates STT → LLM → TTS in a simple pipeline.
    Replaced by AgentOrchestrator in Phase 4 — same interface.
    """

    def __init__(self):
        self.llm = create_llm_provider()
        self.stt = create_stt_provider()
        self.tts = create_tts_provider()
        self.assessment = create_assessment_provider()
        self._active_sessions: dict[str, DialogueSession] = {}

    # ---- Session management ----

    def create_session(self, session_id: str, conversation_id: UUID, user_id: UUID,
                       scenario: dict | None = None, user_profile: dict | None = None) -> DialogueSession:
        session = DialogueSession(
            session_id=session_id,
            conversation_id=conversation_id,
            user_id=user_id,
            scenario=scenario,
            user_profile=user_profile,
        )
        self._active_sessions[session_id] = session
        return session

    def get_session(self, session_id: str) -> DialogueSession | None:
        return self._active_sessions.get(session_id)

    def end_session(self, session_id: str) -> DialogueSession | None:
        session = self._active_sessions.pop(session_id, None)
        if session:
            session.is_active = False
        return session

    # ---- Turn processing ----

    async def process_audio_turn(
        self, session_id: str, audio_data: bytes
    ) -> dict:
        """Process one audio turn through the full AI pipeline.

        Returns:
            dict with keys: transcript, ai_text, corrections, audio_bytes, latency
        """
        session = self.get_session(session_id)
        if not session:
            return {"error": "Session not found", "code": "SESSION_NOT_FOUND"}

        turn_start = time.monotonic()

        # Step 1: STT — speech to text
        stt_start = time.monotonic()
        transcript = ""
        async for result in self.stt.transcribe_stream(self._chunk_generator(audio_data)):
            if result.is_final:
                transcript = result.text
        latency_stt = int((time.monotonic() - stt_start) * 1000)

        if not transcript.strip():
            return {"error": "No speech detected", "code": "EMPTY_TRANSCRIPT"}

        # Record user message
        session.messages.append({"role": "user", "content": transcript})
        session.message_count += 1

        # Step 2: LLM — generate response + corrections
        llm_start = time.monotonic()
        context = DialogueContext(
            messages=session.messages,
            scenario=session.scenario,
            user_profile=session.user_profile,
            correction_history=session.correction_history,
            session_id=session_id,
        )

        ai_text = ""
        corrections = []
        async for response in self.llm.generate_response(context, stream=False):
            ai_text = response.text
            corrections = response.corrections
        latency_llm = int((time.monotonic() - llm_start) * 1000)

        # Record AI message
        session.messages.append({"role": "assistant", "content": ai_text})
        session.message_count += 1

        # Track corrections
        if corrections:
            session.correction_history.extend(corrections)

        # Step 3: TTS — text to speech
        tts_start = time.monotonic()
        audio_bytes = b""
        try:
            audio_bytes = await self.tts.synthesize(ai_text)
        except Exception:
            pass
        latency_tts = int((time.monotonic() - tts_start) * 1000)

        total_latency = int((time.monotonic() - turn_start) * 1000)

        return {
            "transcript": transcript,
            "ai_text": ai_text,
            "corrections": corrections,
            "audio_bytes": audio_bytes,
            "latency": {
                "stt_ms": latency_stt,
                "llm_ms": latency_llm,
                "tts_ms": latency_tts,
                "total_ms": total_latency,
            },
            "message_count": session.message_count,
        }

    async def process_text_turn(self, session_id: str, text: str) -> dict:
        """Process a text-only turn (no STT)."""
        return await self.process_audio_turn(session_id, b"")

    async def end_session_and_assess(self, session_id: str) -> dict:
        """End session and generate final assessment."""
        session = self.end_session(session_id)
        if not session:
            return {"error": "Session not found"}

        # Build assessment from session
        if not session.messages:
            return {"assessment": None}

        # Count user words
        user_words = sum(
            len(m.get("content", "").split())
            for m in session.messages
            if m.get("role") == "user"
        )

        # Basic metrics
        correction_count = len(session.correction_history)

        return {
            "session_id": session_id,
            "conversation_id": str(session.conversation_id),
            "message_count": session.message_count,
            "user_word_count": user_words,
            "corrections_count": correction_count,
            "corrections": session.correction_history[-20:],  # last 20
        }

    # ---- Helpers ----

    async def _chunk_generator(self, data: bytes):
        """Helper: yield bytes as a single chunk."""
        yield data


# Singleton
dialogue_service = DialogueService()
