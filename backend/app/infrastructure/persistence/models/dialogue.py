"""Dialogue-related models: Scenario, Conversation, Message."""
import uuid
from datetime import datetime, timezone
from sqlalchemy import String, Integer, Float, Text, Boolean, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base, UUIDMixin, utcnow


class Scenario(Base, UUIDMixin):
    __tablename__ = "scenarios"

    title: Mapped[str] = mapped_column(String(200))
    title_cn: Mapped[str | None] = mapped_column(String(200))
    category: Mapped[str] = mapped_column(String(50))  # daily/business/travel/interview/academic
    cefr_level: Mapped[str] = mapped_column(String(4))
    ai_role_desc: Mapped[str] = mapped_column(Text)
    user_role_desc: Mapped[str | None] = mapped_column(Text)
    setting_json: Mapped[dict | None] = mapped_column(JSONB)
    opening_line: Mapped[str | None] = mapped_column(Text)
    suggested_topics: Mapped[list | None] = mapped_column(JSONB)
    is_premium: Mapped[bool] = mapped_column(Boolean, default=False)
    is_published: Mapped[bool] = mapped_column(Boolean, default=False)
    sort_order: Mapped[int] = mapped_column(Integer, default=0)
    usage_count: Mapped[int] = mapped_column(Integer, default=0)
    avg_rating: Mapped[float | None] = mapped_column(Float)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class Conversation(Base, UUIDMixin):
    __tablename__ = "conversations"

    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"))
    scenario_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("scenarios.id"))
    title: Mapped[str | None] = mapped_column(String(300))
    status: Mapped[str] = mapped_column(String(20), default="active")
    duration_seconds: Mapped[int] = mapped_column(Integer, default=0)
    message_count: Mapped[int] = mapped_column(Integer, default=0)
    word_count: Mapped[int] = mapped_column(Integer, default=0)
    metadata_json: Mapped[dict | None] = mapped_column(JSONB)
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    ended_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    # Relations
    user = relationship("User", back_populates="conversations")
    messages = relationship("Message", back_populates="conversation", order_by="Message.sequence_num")


class Message(Base, UUIDMixin):
    __tablename__ = "messages"

    conversation_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("conversations.id", ondelete="CASCADE")
    )
    role: Mapped[str] = mapped_column(String(10))   # user/assistant/system
    content: Mapped[str] = mapped_column(Text)
    translation: Mapped[str | None] = mapped_column(Text)
    correction_json: Mapped[list | None] = mapped_column(JSONB)
    audio_url: Mapped[str | None] = mapped_column(String(500))
    audio_duration: Mapped[float | None] = mapped_column(Float)
    latency_stt_ms: Mapped[int | None] = mapped_column(Integer)
    latency_llm_ms: Mapped[int | None] = mapped_column(Integer)
    latency_tts_ms: Mapped[int | None] = mapped_column(Integer)
    sequence_num: Mapped[int] = mapped_column(Integer)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    # Relations
    conversation = relationship("Conversation", back_populates="messages")
