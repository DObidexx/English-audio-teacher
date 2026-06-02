"""Practice session REST endpoints (WebSocket is used for real-time, these are metadata)."""
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_current_user
from app.infrastructure.persistence.database import get_db
from app.infrastructure.persistence.models.dialogue import Conversation, Scenario
from app.infrastructure.persistence.models.user import User
from app.schemas.common import ApiResponse
from app.schemas.practice import StartSessionRequest, SessionCreatedResponse

router = APIRouter()


@router.post("/start", response_model=ApiResponse[SessionCreatedResponse])
async def start_session(
    body: StartSessionRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    scenario = None
    opening_line = None

    if body.scenario_id:
        from sqlalchemy import select

        result = await db.execute(select(Scenario).where(Scenario.id == body.scenario_id))
        scenario = result.scalar_one_or_none()
        if not scenario:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Scenario not found")

        opening_line = scenario.opening_line

    # Create conversation record
    conversation = Conversation(
        user_id=current_user.id,
        scenario_id=body.scenario_id,
        title=scenario.title if scenario else "Free Talk",
    )
    db.add(conversation)
    await db.flush()
    await db.refresh(conversation)

    import uuid

    session_id = str(uuid.uuid4())

    scenario_data = None
    if scenario:
        scenario_data = {
            "id": str(scenario.id),
            "title": scenario.title,
            "category": scenario.category,
            "cefr_level": scenario.cefr_level,
            "ai_role_desc": scenario.ai_role_desc,
            "user_role_desc": scenario.user_role_desc,
            "setting": scenario.setting_json,
        }

    return ApiResponse(
        data=SessionCreatedResponse(
            session_id=session_id,
            conversation_id=conversation.id,
            scenario=scenario_data,
            opening_line=opening_line,
        )
    )
