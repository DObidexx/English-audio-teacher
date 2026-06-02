"""User profile and progress endpoints."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_current_user
from app.infrastructure.persistence.database import get_db
from app.infrastructure.persistence.models.user import User
from app.infrastructure.persistence.models.dialogue import Conversation, Message
from app.schemas.auth import UserBrief
from app.schemas.common import ApiResponse
from app.schemas.user import UserProfileUpdate, UserProgress

router = APIRouter()


@router.get("/me", response_model=ApiResponse[UserBrief])
async def get_me(current_user: User = Depends(get_current_user)):
    return ApiResponse(data=UserBrief.model_validate(current_user))


@router.patch("/me", response_model=ApiResponse[UserBrief])
async def update_me(
    body: UserProfileUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    update_data = body.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(current_user, key, value)
    await db.flush()
    await db.refresh(current_user)
    return ApiResponse(data=UserBrief.model_validate(current_user))


@router.get("/me/progress", response_model=ApiResponse[UserProgress])
async def get_my_progress(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    # Count conversations
    conv_count = await db.scalar(
        select(func.count(Conversation.id)).where(Conversation.user_id == current_user.id)
    )

    # Total duration
    total_dur = await db.scalar(
        select(func.coalesce(func.sum(Conversation.duration_seconds), 0)).where(
            Conversation.user_id == current_user.id
        )
    )

    # Total words
    total_words = await db.scalar(
        select(func.coalesce(func.sum(Conversation.word_count), 0)).where(
            Conversation.user_id == current_user.id
        )
    )

    # Streak — simplified; production would query a daily-activity table
    from datetime import date

    progress = UserProgress(
        total_conversations=conv_count or 0,
        total_duration_min=(total_dur or 0) // 60,
        total_words=total_words or 0,
        streak_days=0,
        longest_streak=0,
        level_progress=0,
        last_active_date=date.today(),
    )
    return ApiResponse(data=progress)
