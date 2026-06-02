"""User schemas."""
from datetime import date
from uuid import UUID

from pydantic import BaseModel


class UserProfileUpdate(BaseModel):
    display_name: str | None = None
    avatar_url: str | None = None
    cefr_level: str | None = None
    learning_goal: str | None = None
    daily_target_min: int | None = None


class UserProgress(BaseModel):
    total_conversations: int = 0
    total_duration_min: int = 0
    total_words: int = 0
    streak_days: int = 0
    longest_streak: int = 0
    level_progress: int = 0
    last_active_date: date | None = None
