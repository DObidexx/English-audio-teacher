"""Practice session schemas."""
from uuid import UUID

from pydantic import BaseModel


class StartSessionRequest(BaseModel):
    scenario_id: UUID | None = None


class SessionCreatedResponse(BaseModel):
    session_id: str
    conversation_id: UUID
    scenario: dict | None = None
    opening_line: str | None = None


class AudioChunkMessage(BaseModel):
    session_id: str
    audio_data: bytes | None = None
    sample_rate: int = 16000


class StopSpeakingMessage(BaseModel):
    session_id: str


class EndSessionRequest(BaseModel):
    session_id: str
    request_assessment: bool = True
