"""API v1 router — aggregates all sub-routers."""
from fastapi import APIRouter

from app.api.v1.auth import router as auth_router
from app.api.v1.users import router as users_router
from app.api.v1.scenarios import router as scenarios_router
from app.api.v1.conversations import router as conversations_router
from app.api.v1.practice import router as practice_router
from app.api.v1.assessment import router as assessment_router

api_router = APIRouter()

api_router.include_router(auth_router, prefix="/auth", tags=["Auth"])
api_router.include_router(users_router, prefix="/users", tags=["Users"])
api_router.include_router(scenarios_router, prefix="/scenarios", tags=["Scenarios"])
api_router.include_router(conversations_router, prefix="/conversations", tags=["Conversations"])
api_router.include_router(practice_router, prefix="/practice", tags=["Practice"])
api_router.include_router(assessment_router, prefix="/assessments", tags=["Assessments"])
