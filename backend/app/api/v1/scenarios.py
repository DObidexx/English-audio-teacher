"""Scenario browsing endpoints."""
from fastapi import APIRouter, Depends, Query
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_optional_user
from app.infrastructure.persistence.database import get_db
from app.infrastructure.persistence.models.dialogue import Scenario
from app.infrastructure.persistence.models.user import User
from app.schemas.common import ApiResponse, PaginatedResponse
from app.schemas.dialogue import ScenarioFilter, ScenarioResponse

router = APIRouter()


@router.get("", response_model=ApiResponse[PaginatedResponse[ScenarioResponse]])
async def list_scenarios(
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    category: str | None = None,
    cefr_level: str | None = None,
    is_premium: bool | None = None,
    current_user: User | None = Depends(get_optional_user),
    db: AsyncSession = Depends(get_db),
):
    stmt = select(Scenario).where(Scenario.is_published == True)

    if category:
        stmt = stmt.where(Scenario.category == category)
    if cefr_level:
        stmt = stmt.where(Scenario.cefr_level == cefr_level)
    if is_premium is not None:
        stmt = stmt.where(Scenario.is_premium == is_premium)

    stmt = stmt.order_by(Scenario.sort_order, Scenario.usage_count.desc())

    # Count
    count_stmt = select(func.count()).select_from(stmt.subquery())
    total = await db.scalar(count_stmt)

    # Paginate
    stmt = stmt.offset((page - 1) * limit).limit(limit)
    result = await db.execute(stmt)
    items = [ScenarioResponse.model_validate(s) for s in result.scalars().all()]

    return ApiResponse(data=PaginatedResponse(items=items, total=total or 0, page=page, limit=limit))


@router.get("/{scenario_id}", response_model=ApiResponse[ScenarioResponse])
async def get_scenario(
    scenario_id: str,
    db: AsyncSession = Depends(get_db),
):
    from uuid import UUID

    result = await db.execute(select(Scenario).where(Scenario.id == UUID(scenario_id)))
    scenario = result.scalar_one_or_none()
    if not scenario:
        from fastapi import HTTPException, status
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Scenario not found")
    return ApiResponse(data=ScenarioResponse.model_validate(scenario))
