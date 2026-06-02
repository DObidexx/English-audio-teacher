"""User model."""
import uuid
from sqlalchemy import String, Boolean
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID

from .base import Base, TimestampMixin, UUIDMixin


class User(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "users"

    phone: Mapped[str | None] = mapped_column(String(20), unique=True)
    email: Mapped[str | None] = mapped_column(String(255), unique=True)
    password_hash: Mapped[str | None] = mapped_column(String(255))
    display_name: Mapped[str | None] = mapped_column(String(100))
    avatar_url: Mapped[str | None] = mapped_column(String(500))
    cefr_level: Mapped[str] = mapped_column(String(4), default="A1")
    native_language: Mapped[str] = mapped_column(String(10), default="zh-CN")
    learning_goal: Mapped[str | None] = mapped_column(String(50))
    daily_target_min: Mapped[int] = mapped_column(default=20)
    oauth_provider: Mapped[str | None] = mapped_column(String(20))
    oauth_id: Mapped[str | None] = mapped_column(String(255))
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    # Relations
    conversations = relationship("Conversation", back_populates="user")
    assessments = relationship("Assessment", back_populates="user")
    subscriptions = relationship("Subscription", back_populates="user")
