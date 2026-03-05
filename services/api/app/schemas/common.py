"""通用响应Schema"""

from typing import Generic, TypeVar

from pydantic import BaseModel

T = TypeVar("T")


class MessageResponse(BaseModel):
    """消息响应Schema"""

    message: str


class ErrorResponse(BaseModel):
    """错误响应Schema"""

    detail: str
    code: str | None = None


class PaginatedResponse(BaseModel, Generic[T]):
    """分页响应Schema"""

    items: list[T]
    total: int
    page: int
    page_size: int
    total_pages: int

    @classmethod
    def create(cls, items: list[T], total: int, page: int, page_size: int) -> "PaginatedResponse[T]":
        total_pages = (total + page_size - 1) // page_size
        return cls(items=items, total=total, page=page, page_size=page_size, total_pages=total_pages)