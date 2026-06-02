"""Shared Pydantic response models."""
from typing import Generic, TypeVar

from pydantic import BaseModel

T = TypeVar("T")


class PaginatedResponse(BaseModel, Generic[T]):
    items: list[T]
    total: int
    page: int
    limit: int


class ApiResponse(BaseModel, Generic[T]):
    success: bool = True
    data: T
    error: dict | None = None
