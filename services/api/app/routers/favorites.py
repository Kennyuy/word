"""生词本路由"""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.routers.users import get_current_user
from app.schemas.common import MessageResponse, PaginatedResponse
from app.schemas.user import UserResponse
from app.schemas.word import WordResponse
from app.services.word import (
    add_favorite_word,
    get_user_favorites,
    is_word_favorited,
    remove_favorite_word,
    update_favorite_note,
)

router = APIRouter()


@router.get("/", response_model=PaginatedResponse[WordResponse])
async def get_favorites(
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[UserResponse, Depends(get_current_user)],
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
) -> PaginatedResponse[WordResponse]:
    """获取生词本列表"""
    favorites, total = await get_user_favorites(db, current_user.id, page, page_size)
    items = [WordResponse.model_validate(f.word) for f in favorites]
    return PaginatedResponse.create(items, total, page, page_size)


@router.post("/{word_id}", response_model=MessageResponse, status_code=status.HTTP_201_CREATED)
async def add_to_favorites(
    word_id: int,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[UserResponse, Depends(get_current_user)],
    note: str | None = Query(None, description="笔记"),
) -> MessageResponse:
    """添加词汇到生词本"""
    favorite = await add_favorite_word(db, current_user.id, word_id, note)
    if favorite:
        await db.commit()
    return MessageResponse(message="已添加到生词本")


@router.delete("/{word_id}", response_model=MessageResponse)
async def remove_from_favorites(
    word_id: int,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[UserResponse, Depends(get_current_user)],
) -> MessageResponse:
    """从生词本移除词汇"""
    removed = await remove_favorite_word(db, current_user.id, word_id)
    if not removed:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="词汇不在生词本中")
    await db.commit()
    return MessageResponse(message="已从生词本移除")


@router.patch("/{word_id}/note", response_model=MessageResponse)
async def update_note(
    word_id: int,
    note: str = Query(..., description="笔记内容"),
    db: Annotated[AsyncSession, Depends(get_db)] = None,
    current_user: Annotated[UserResponse, Depends(get_current_user)] = None,
) -> MessageResponse:
    """更新生词本笔记"""
    favorite = await update_favorite_note(db, current_user.id, word_id, note)
    if not favorite:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="词汇不在生词本中")
    await db.commit()
    return MessageResponse(message="笔记已更新")


@router.get("/{word_id}/status", response_model=dict)
async def check_favorite_status(
    word_id: int,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[UserResponse, Depends(get_current_user)],
) -> dict:
    """检查词汇是否在生词本中"""
    is_favorited = await is_word_favorited(db, current_user.id, word_id)
    return {"word_id": word_id, "is_favorited": is_favorited}