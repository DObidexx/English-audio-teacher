"""Assessment endpoints."""
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_current_user
from app.infrastructure.persistence.database import get_db
from app.infrastructure.persistence.models.user import User
from app.infrastructure.persistence.models.assessment import Assessment
from app.schemas.common import ApiResponse, PaginatedResponse
from app.schemas.dialogue import AssessmentResponse

router = APIRouter()


@router.get("", response_model=ApiResponse[PaginatedResponse[AssessmentResponse]])
async def list_assessments(
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    stmt = (
        select(Assessment)
        .where(Assessment.user_id == current_user.id)
        .order_by(Assessment.completed_at.desc())
    )

    count_stmt = select(func.count()).select_from(stmt.subquery())
    total = await db.scalar(count_stmt)

    stmt = stmt.offset((page - 1) * limit).limit(limit)
    result = await db.execute(stmt)
    items = [AssessmentResponse.model_validate(a) for a in result.scalars().all()]

    return ApiResponse(data=PaginatedResponse(items=items, total=total or 0, page=page, limit=limit))


@router.get("/{assessment_id}", response_model=ApiResponse[AssessmentResponse])
async def get_assessment(
    assessment_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Assessment).where(
            Assessment.id == UUID(assessment_id),
            Assessment.user_id == current_user.id,
        )
    )
    assessment = result.scalar_one_or_none()
    if not assessment:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Assessment not found")

    return ApiResponse(data=AssessmentResponse.model_validate(assessment))
