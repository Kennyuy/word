"""学习统计路由"""

from datetime import date
from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.routers.users import get_current_user
from app.schemas.stats import (
    AccuracyDistributionResponse,
    LeaderboardEntry,
    LeaderboardResponse,
    LearningAnalyticsResponse,
    LearningCurvePoint,
    LearningCurveResponse,
    MonthlyStatsResponse,
    StudyTimeDistributionResponse,
    VocabularyGrowthPoint,
    VocabularyGrowthResponse,
    WeeklyStatsResponse,
    YearlyStatsResponse,
)
from app.schemas.user import UserResponse
from app.services import analytics
from app.services.learning import (
    get_calendar,
    get_learning_stats,
    get_learning_curve,
    get_weekly_stats,
    get_monthly_stats,
)

router = APIRouter()


@router.get("/overview", response_model=dict)
async def get_stats_overview(
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[UserResponse, Depends(get_current_user)],
) -> dict:
    """获取统计概览"""
    stats = await get_learning_stats(db, current_user.id)
    return stats


@router.get("/weekly", response_model=WeeklyStatsResponse)
async def get_weekly(
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[UserResponse, Depends(get_current_user)],
) -> WeeklyStatsResponse:
    """获取本周统计"""
    stats = await get_weekly_stats(db, current_user.id)

    from datetime import timedelta
    today = date.today()
    week_start = today - timedelta(days=today.weekday())
    week_end = week_start + timedelta(days=6)

    return WeeklyStatsResponse(
        week_start=week_start,
        week_end=week_end,
        total_learned=stats["total_learned"],
        total_reviewed=stats["total_reviewed"],
        total_correct=int(stats["accuracy"] * stats["total_reviewed"] / 100) if stats["total_reviewed"] > 0 else 0,
        total_wrong=stats["total_reviewed"] - int(stats["accuracy"] * stats["total_reviewed"] / 100) if stats["total_reviewed"] > 0 else 0,
        accuracy=stats["accuracy"],
        total_time=stats["total_time"],
        active_days=stats["active_days"],
        daily_goal=stats["daily_goal"],
        goal_achieved_days=stats["goal_achieved_days"],
    )


@router.get("/monthly", response_model=MonthlyStatsResponse)
async def get_monthly(
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[UserResponse, Depends(get_current_user)],
) -> MonthlyStatsResponse:
    """获取本月统计"""
    stats = await get_monthly_stats(db, current_user.id)
    today = date.today()

    return MonthlyStatsResponse(
        month=today.month,
        year=today.year,
        total_learned=stats["total_learned"],
        total_reviewed=stats["total_reviewed"],
        total_correct=int(stats["accuracy"] * stats["total_reviewed"] / 100) if stats["total_reviewed"] > 0 else 0,
        total_wrong=stats["total_reviewed"] - int(stats["accuracy"] * stats["total_reviewed"] / 100) if stats["total_reviewed"] > 0 else 0,
        accuracy=stats["accuracy"],
        total_time=stats["total_time"],
        active_days=stats["active_days"],
        daily_goal=20,
        goal_achieved_days=0,
    )


@router.get("/yearly", response_model=YearlyStatsResponse)
async def get_yearly(
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[UserResponse, Depends(get_current_user)],
) -> YearlyStatsResponse:
    """获取本年统计"""
    stats = await analytics.get_yearly_stats(db, current_user.id)
    return YearlyStatsResponse(**stats)


@router.get("/curve", response_model=LearningCurveResponse)
async def get_curve(
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[UserResponse, Depends(get_current_user)],
    period: str = Query("month", description="时间周期: week/month/year"),
) -> LearningCurveResponse:
    """获取学习曲线数据"""
    days_map = {"week": 7, "month": 30, "year": 365}
    days = days_map.get(period, 30)

    curve_data = await get_learning_curve(db, current_user.id, days)

    data = [
        LearningCurvePoint(
            date=point["date"],
            words_learned=point["words_learned"],
            words_reviewed=point["words_reviewed"],
            accuracy=point["accuracy"],
            study_time=point["study_time"],
        )
        for point in curve_data
    ]

    return LearningCurveResponse(period=period, data=data)


@router.get("/vocabulary-growth", response_model=VocabularyGrowthResponse)
async def get_vocab_growth(
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[UserResponse, Depends(get_current_user)],
    period: str = Query("month", description="时间周期: week/month/year"),
) -> VocabularyGrowthResponse:
    """获取词汇增长趋势"""
    growth_data = await analytics.get_vocabulary_growth(db, current_user.id, period)

    data = [
        VocabularyGrowthPoint(
            date=point["date"],
            total_words=point["total_words"],
            new_words=point["new_words"],
            mastered_words=point["mastered_words"],
        )
        for point in growth_data
    ]

    return VocabularyGrowthResponse(period=period, data=data)


@router.get("/accuracy-distribution", response_model=AccuracyDistributionResponse)
async def get_accuracy_dist(
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[UserResponse, Depends(get_current_user)],
) -> AccuracyDistributionResponse:
    """获取正确率分布"""
    distribution = await analytics.get_accuracy_distribution(db, current_user.id)
    return AccuracyDistributionResponse(**distribution)


@router.get("/study-time-distribution", response_model=StudyTimeDistributionResponse)
async def get_study_time_dist(
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[UserResponse, Depends(get_current_user)],
) -> StudyTimeDistributionResponse:
    """获取学习时间分布"""
    distribution = await analytics.get_study_time_distribution(db, current_user.id)
    return StudyTimeDistributionResponse(**distribution)


@router.get("/analytics", response_model=LearningAnalyticsResponse)
async def get_analytics(
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[UserResponse, Depends(get_current_user)],
) -> LearningAnalyticsResponse:
    """获取学习分析洞察"""
    analysis = await analytics.get_learning_analytics(db, current_user.id)
    return LearningAnalyticsResponse(**analysis)