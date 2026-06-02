"""Conversation history endpoints."""
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.deps import get_current_user
from app.infrastructure.persistence.database import get_db
from app.infrastructure.persistence.models.dialogue import Conversation, Message
from app.infrastructure.persistence.models.user import User
from app.schemas.common import ApiResponse, PaginatedResponse
from app.schemas.dialogue import (
    ConversationDetail,
    ConversationResponse,
    MessageResponse,
)

router = APIRouter()


@router.get("", response_model=ApiResponse[PaginatedResponse[ConversationResponse]])
async def list_conversations(
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    stmt = (
        select(Conversation)
        .where(Conversation.user_id == current_user.id)
        .order_by(Conversation.started_at.desc())
    )

    count_stmt = select(func.count()).select_from(stmt.subquery())
    total = await db.scalar(count_stmt)

    stmt = stmt.offset((page - 1) * limit).limit(limit)
    result = await db.execute(stmt)
    items = [ConversationResponse.model_validate(c) for c in result.scalars().all()]

    return ApiResponse(data=PaginatedResponse(items=items, total=total or 0, page=page, limit=limit))


@router.get("/{conversation_id}", response_model=ApiResponse[ConversationDetail])
async def get_conversation(
    conversation_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Conversation)
        .where(Conversation.id == UUID(conversation_id), Conversation.user_id == current_user.id)
        .options(selectinload(Conversation.messages))
    )
    conv = result.scalar_one_or_none()
    if not conv:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Conversation not found")

    detail = ConversationDetail.model_validate(conv)
    detail.messages = [MessageResponse.model_validate(m) for m in conv.messages]
    return ApiResponse(data=detail)


@router.delete("/{conversation_id}", response_model=ApiResponse[dict])
async def delete_conversation(
    conversation_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Conversation).where(
            Conversation.id == UUID(conversation_id), Conversation.user_id == current_user.id
        )
    )
    conv = result.scalar_one_or_none()
    if not conv:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Conversation not found")

    await db.delete(conv)
    return ApiResponse(data={"deleted": str(conversation_id)})
