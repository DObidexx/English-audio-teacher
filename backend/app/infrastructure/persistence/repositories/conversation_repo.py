"""Conversation-specific repository."""
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.infrastructure.persistence.models.dialogue import Conversation, Message
from app.infrastructure.persistence.repositories.base import BaseRepository


class ConversationRepository(BaseRepository[Conversation]):
    model = Conversation

    async def get_with_messages(self, conversation_id: UUID) -> Conversation | None:
        from sqlalchemy.orm import selectinload

        result = await self.db.execute(
            select(Conversation)
            .where(Conversation.id == conversation_id)
            .options(selectinload(Conversation.messages))
        )
        return result.scalar_one_or_none()

    async def get_by_user(self, user_id: UUID, page: int = 1, limit: int = 20) -> list[Conversation]:
        stmt = (
            select(Conversation)
            .where(Conversation.user_id == user_id)
            .order_by(Conversation.started_at.desc())
            .offset((page - 1) * limit)
            .limit(limit)
        )
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def add_message(
        self,
        conversation_id: UUID,
        role: str,
        content: str,
        sequence_num: int,
        audio_url: str | None = None,
        audio_duration: float | None = None,
        correction_json: list | None = None,
        translation: str | None = None,
    ) -> Message:
        msg = Message(
            conversation_id=conversation_id,
            role=role,
            content=content,
            sequence_num=sequence_num,
            audio_url=audio_url,
            audio_duration=audio_duration,
            correction_json=correction_json,
            translation=translation,
        )
        self.db.add(msg)
        await self.db.flush()
        await self.db.refresh(msg)
        return msg
