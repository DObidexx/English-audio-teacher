"""Dialogue schemas — match frontend types exactly."""
from datetime import datetime
from uuid import UUID

from pydantic import BaseModel


# ---- Scenario ----

class ScenarioSetting(BaseModel):
    location: str = ""
    time: str = ""
    atmosphere: str = ""


class ScenarioResponse(BaseModel):
    id: UUID
    title: str
    title_cn: str | None
    category: str
    cefr_level: str
    ai_role_desc: str
    user_role_desc: str | None = None
    setting: ScenarioSetting | None = None
    opening_line: str | None = None
    suggested_topics: list[str] | None = None
    is_premium: bool = False
    usage_count: int = 0
    avg_rating: float | None = None

    model_config = {"from_attributes": True}


# ---- Correction ----

class Correction(BaseModel):
    original: str
    type: str
    correction: str
    explanation_cn: str = ""


# ---- Message ----

class MessageResponse(BaseModel):
    id: UUID
    conversation_id: UUID
    role: str
    content: str
    translation: str | None = None
    corrections: list[Correction] | None = None
    audio_url: str | None = None
    audio_duration: float | None = None
    latency: dict | None = None
    sequence_num: int
    created_at: datetime

    model_config = {"from_attributes": True}


# ---- Conversation ----

class ConversationResponse(BaseModel):
    id: UUID
    user_id: UUID
    scenario_id: UUID | None = None
    title: str | None = None
    status: str
    duration_seconds: int = 0
    message_count: int = 0
    started_at: datetime
    ended_at: datetime | None = None

    model_config = {"from_attributes": True}


class ConversationDetail(ConversationResponse):
    messages: list[MessageResponse] | None = None


# ---- Assessment ----

class PronunciationScoreItem(BaseModel):
    phoneme: str
    word: str
    score: float
    accuracy_score: float
    native_language_influence: str = ""
    suggested_practice: str = ""


class AssessmentResponse(BaseModel):
    id: UUID
    user_id: UUID
    conversation_id: UUID | None = None
    total_score: float
    fluency_score: float
    pronunciation_score: float
    vocabulary_score: float
    grammar_score: float
    completion_score: float
    pronunciation_details: list[PronunciationScoreItem] | None = None
    summary: str | None = None
    completed_at: datetime

    model_config = {"from_attributes": True}


# ---- Scenario List ----

class ScenarioFilter(BaseModel):
    category: str | None = None
    cefr_level: str | None = None
    is_premium: bool | None = None
