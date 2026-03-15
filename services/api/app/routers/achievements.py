"""成就系统路由"""

from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.routers.users import get_current_user
from app.schemas.learning import AchievementResponse
from app.schemas.stats import ReportResponse
from app.schemas.user import UserResponse
from app.services.achievement import (
    get_all_achievements,
    check_and_unlock_achievements,
    get_achievement_progress,
)
from app.services.report import generate_weekly_report, generate_monthly_report

router = APIRouter()


@router.get("", response_model=list[AchievementResponse])
async def list_achievements(
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[UserResponse, Depends(get_current_user)],
) -> list[AchievementResponse]:
    """获取成就列表"""
    achievements = await get_all_achievements(db, current_user.id)
    return [AchievementResponse(**a) for a in achievements]


@router.get("/progress", response_model=dict)
async def get_progress(
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[UserResponse, Depends(get_current_user)],
) -> dict:
    """获取成就进度"""
    progress = await get_achievement_progress(db, current_user.id)
    return progress


@router.post("/check", response_model=list[AchievementResponse])
async def check_achievements(
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[UserResponse, Depends(get_current_user)],
) -> list[AchievementResponse]:
    """检查并解锁新成就"""
    unlocked = await check_and_unlock_achievements(db, current_user.id)
    return [AchievementResponse(
        id=a.id,
        code=a.code,
        name=a.name,
        description=a.description,
        icon=a.icon,
        points=a.points,
        unlocked=True,
        unlocked_at=None,
    ) for a in unlocked]


@router.get("/report/weekly", response_model=ReportResponse)
async def get_weekly_report(
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[UserResponse, Depends(get_current_user)],
) -> ReportResponse:
    """获取周学习报告"""
    report = await generate_weekly_report(db, current_user.id)
    return ReportResponse(**report)


@router.get("/report/monthly", response_model=ReportResponse)
async def get_monthly_report(
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[UserResponse, Depends(get_current_user)],
) -> ReportResponse:
    """获取月学习报告"""
    report = await generate_monthly_report(db, current_user.id)
    return ReportResponse(**report)