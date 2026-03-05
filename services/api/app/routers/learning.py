"""学习模块路由"""

from datetime import date
from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.routers.users import get_current_user
from app.schemas.common import MessageResponse
from app.schemas.learning import (
    AchievementResponse,
    CalendarResponse,
    DailyStatsResponse,
    LearningRecordCreate,
    LearningRecordResponse,
    LearningStatsResponse,
    TodayWordsResponse,
    UserWordResponse,
)
from app.schemas.user import UserResponse
from app.services.learning import (
    check_and_unlock_achievements,
    get_achievements,
    get_calendar,
    get_daily_stats,
    get_learning_stats,
    get_today_new_words,
    get_today_review_words,
    submit_review,
)

router = APIRouter()


@router.get("/today", response_model=TodayWordsResponse)
async def get_today_words(
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[UserResponse, Depends(get_current_user)],
    new_limit: int = Query(20, ge=1, le=100),
    review_limit: int = Query(50, ge=1, le=200),
) -> TodayWordsResponse:
    """获取今日学习词汇"""
    new_words = await get_today_new_words(db, current_user.id, limit=new_limit)
    review_words = await get_today_review_words(db, current_user.id, limit=review_limit)

    return TodayWordsResponse(
        new_words=[UserWordResponse.model_validate(w) for w in new_words],
        review_words=[UserWordResponse.model_validate(w) for w in review_words],
        total_new=len(new_words),
        total_review=len(review_words),
    )


@router.post("/review", response_model=LearningRecordResponse)
async def create_review(
    record_data: LearningRecordCreate,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[UserResponse, Depends(get_current_user)],
) -> LearningRecordResponse:
    """提交复习结果"""
    record, _ = await submit_review(db, current_user.id, record_data)

    # 检查成就解锁
    await check_and_unlock_achievements(db, current_user.id)

    return LearningRecordResponse.model_validate(record)


@router.get("/stats", response_model=LearningStatsResponse)
async def get_stats(
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[UserResponse, Depends(get_current_user)],
) -> LearningStatsResponse:
    """获取学习统计"""
    stats = await get_learning_stats(db, current_user.id)
    return LearningStatsResponse(**stats)


@router.get("/stats/daily", response_model=DailyStatsResponse | None)
async def get_daily(
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[UserResponse, Depends(get_current_user)],
    target_date: date | None = Query(None),
) -> DailyStatsResponse | None:
    """获取每日统计"""
    stats = await get_daily_stats(db, current_user.id, target_date)
    if not stats:
        return None

    accuracy = 0.0
    if stats.words_reviewed > 0:
        accuracy = round(stats.words_correct / stats.words_reviewed * 100, 1)

    return DailyStatsResponse(
        date=stats.date,
        words_learned=stats.words_learned,
        words_reviewed=stats.words_reviewed,
        words_correct=stats.words_correct,
        words_wrong=stats.words_wrong,
        accuracy=accuracy,
        study_time=stats.study_time,
    )


@router.get("/calendar", response_model=list[CalendarResponse])
async def get_learning_calendar(
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[UserResponse, Depends(get_current_user)],
    year: int = Query(..., ge=2020, le=2100),
    month: int = Query(..., ge=1, le=12),
) -> list[CalendarResponse]:
    """获取打卡日历"""
    stats_list = await get_calendar(db, current_user.id, year, month)
    return [
        CalendarResponse(
            date=s.date,
            words_learned=s.words_learned,
            words_reviewed=s.words_reviewed,
            study_time=s.study_time,
            has_record=True,
        )
        for s in stats_list
    ]


@router.get("/achievements", response_model=list[AchievementResponse])
async def get_user_achievements(
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[UserResponse, Depends(get_current_user)],
) -> list[AchievementResponse]:
    """获取成就列表"""
    achievements = await get_achievements(db, current_user.id)
    return [AchievementResponse(**a) for a in achievements]


@router.post("/start", response_model=MessageResponse)
async def start_session(
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[UserResponse, Depends(get_current_user)],
    book_id: int | None = Query(None),
) -> MessageResponse:
    """开始学习会话"""
    # TODO: 实现学习会话管理（可选功能）
    return MessageResponse(message="学习会话已开始")