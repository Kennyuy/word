"""排行榜路由"""

from datetime import datetime
from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.routers.users import get_current_user
from app.schemas.stats import LeaderboardEntry, LeaderboardResponse
from app.schemas.user import UserResponse
from app.services.leaderboard import get_leaderboard, get_user_rank

router = APIRouter()


@router.get("", response_model=LeaderboardResponse)
async def get_global_leaderboard(
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[UserResponse, Depends(get_current_user)],
    period: str = Query("weekly", description="时间周期: daily/weekly/monthly"),
    type: str = Query("words", description="排行类型: words/streak/accuracy"),
    limit: int = Query(50, ge=1, le=100),
) -> LeaderboardResponse:
    """获取排行榜"""
    entries = await get_leaderboard(db, period, type, limit)

    # 获取当前用户排名
    my_rank = await get_user_rank(db, current_user.id, period, type)

    return LeaderboardResponse(
        period=period,
        type=type,
        updated_at=datetime.utcnow(),
        entries=[LeaderboardEntry(**e) for e in entries],
        my_rank=my_rank,
    )


@router.get("/friends", response_model=LeaderboardResponse)
async def get_friends_leaderboard(
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[UserResponse, Depends(get_current_user)],
    period: str = Query("weekly", description="时间周期: daily/weekly/monthly"),
    type: str = Query("words", description="排行类型: words/streak/accuracy"),
) -> LeaderboardResponse:
    """获取好友排行榜 - 需要实现好友系统后支持"""
    entries = []
    my_rank = None

    return LeaderboardResponse(
        period=period,
        type=type,
        updated_at=datetime.utcnow(),
        entries=[LeaderboardEntry(**e) for e in entries],
        my_rank=my_rank,
    )


@router.get("/my-rank", response_model=int | None)
async def get_my_rank(
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[UserResponse, Depends(get_current_user)],
    period: str = Query("weekly", description="时间周期: daily/weekly/monthly"),
    type: str = Query("words", description="排行类型: words/streak/accuracy"),
) -> int | None:
    """获取我的排名"""
    rank = await get_user_rank(db, current_user.id, period, type)
    return rank