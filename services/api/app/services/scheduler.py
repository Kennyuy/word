"""学习调度服务模块

实现基于艾宾浩斯遗忘曲线的智能学习调度，包括：
- 今日学习任务推荐
- 复习优先级排序
- 学习负荷均衡
- 预测学习效果
"""

from datetime import date, timedelta
from typing import Any

from sqlalchemy import and_, func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.learning import DailyStats, LearningRecord, UserWord
from app.models.word import Word, WordBook, WordBookWord
from app.services.sm2 import get_review_priority, estimate_retention


async def get_today_learning_plan(
    db: AsyncSession,
    user_id: int,
    new_limit: int = 20,
    review_limit: int = 50,
) -> dict[str, Any]:
    """
    获取今日学习计划

    Args:
        db: 数据库会话
        user_id: 用户ID
        new_limit: 新词上限
        review_limit: 复习上限

    Returns:
        包含新词、复习词、预测学习时长的计划
    """
    today = date.today()

    # 获取今日新词
    new_words = await _get_new_words(db, user_id, new_limit)

    # 获取今日复习词（按优先级排序）
    review_words = await _get_review_words(db, user_id, review_limit)

    # 计算预测学习时长（平均每词30秒）
    total_words = len(new_words) + len(review_words)
    estimated_time = total_words * 30

    # 获取学习统计
    stats = await _get_learning_statistics(db, user_id)

    return {
        "date": today.isoformat(),
        "new_words": new_words,
        "review_words": review_words,
        "total_new": len(new_words),
        "total_review": len(review_words),
        "estimated_time_seconds": estimated_time,
        "statistics": stats,
    }


async def _get_new_words(
    db: AsyncSession,
    user_id: int,
    limit: int,
) -> list[UserWord]:
    """获取今日新词（从未学过的词汇）"""
    # 查找用户已选择的词书中的新词
    result = await db.execute(
        select(UserWord)
        .options(selectinload(UserWord.word).selectinload(Word.definitions))
        .where(
            UserWord.user_id == user_id,
            UserWord.status == 0,  # 新词状态
        )
        .limit(limit)
    )
    return list(result.scalars().all())


async def _get_review_words(
    db: AsyncSession,
    user_id: int,
    limit: int,
) -> list[UserWord]:
    """获取今日复习词（到期的词汇，按优先级排序）"""
    today = date.today()

    # 查找到期的复习词
    result = await db.execute(
        select(UserWord)
        .options(selectinload(UserWord.word).selectinload(Word.definitions))
        .where(
            UserWord.user_id == user_id,
            UserWord.status.in_([1, 2]),  # 学习中或已掌握
            UserWord.next_review_at <= today,
        )
    )
    words = list(result.scalars().all())

    # 计算每个词的复习优先级并排序
    today_date = date.today()
    words_with_priority = []
    for uw in words:
        if uw.next_review_at:
            days_overdue = (today_date - uw.next_review_at).days
            priority = get_review_priority(
                days_overdue=days_overdue,
                easiness_factor=uw.easiness_factor,
                repetitions=uw.repetitions,
            )
            words_with_priority.append((priority, uw))

    # 按优先级降序排序
    words_with_priority.sort(key=lambda x: x[0], reverse=True)

    return [w for _, w in words_with_priority[:limit]]


async def _get_learning_statistics(
    db: AsyncSession,
    user_id: int,
) -> dict[str, Any]:
    """获取学习统计数据"""
    today = date.today()

    # 总学习词汇数
    total_learned = await db.execute(
        select(func.count()).select_from(UserWord).where(
            UserWord.user_id == user_id,
            UserWord.status > 0,
        )
    )
    total_learned_count = total_learned.scalar() or 0

    # 已掌握词汇数
    mastered = await db.execute(
        select(func.count()).select_from(UserWord).where(
            UserWord.user_id == user_id,
            UserWord.status == 2,
        )
    )
    mastered_count = mastered.scalar() or 0

    # 连续学习天数
    streak = await _calculate_streak(db, user_id)

    # 今日已学
    today_stats = await db.execute(
        select(DailyStats).where(
            DailyStats.user_id == user_id,
            DailyStats.date == today,
        )
    )
    today_data = today_stats.scalar_one_or_none()

    return {
        "total_learned": total_learned_count,
        "mastered": mastered_count,
        "streak_days": streak,
        "today_learned": today_data.words_learned if today_data else 0,
        "today_reviewed": today_data.words_reviewed if today_data else 0,
    }


async def _calculate_streak(db: AsyncSession, user_id: int) -> int:
    """计算连续学习天数"""
    today = date.today()
    streak = 0

    for i in range(365):  # 最多计算一年
        check_date = today - timedelta(days=i)
        result = await db.execute(
            select(DailyStats).where(
                DailyStats.user_id == user_id,
                DailyStats.date == check_date,
                DailyStats.words_learned + DailyStats.words_reviewed > 0,
            )
        )
        if result.scalar_one_or_none():
            streak += 1
        else:
            break

    return streak


async def get_retention_forecast(
    db: AsyncSession,
    user_id: int,
    days: int = 7,
) -> list[dict[str, Any]]:
    """
    预测未来几天的记忆保持情况

    Args:
        db: 数据库会话
        user_id: 用户ID
        days: 预测天数

    Returns:
        每天的预测保持率列表
    """
    today = date.today()

    # 获取用户所有已学词汇
    result = await db.execute(
        select(UserWord).where(
            UserWord.user_id == user_id,
            UserWord.status > 0,
            UserWord.last_review_at.isnot(None),
        )
    )
    user_words = list(result.scalars().all())

    forecasts = []
    for day_offset in range(1, days + 1):
        forecast_date = today + timedelta(days=day_offset)
        total_retention = 0.0

        for uw in user_words:
            if uw.last_review_at:
                days_since_review = (forecast_date - uw.last_review_at.date()).days
                retention = estimate_retention(
                    days_since_review=days_since_review,
                    easiness_factor=uw.easiness_factor,
                )
                total_retention += retention

        avg_retention = total_retention / len(user_words) if user_words else 0.0

        forecasts.append({
            "date": forecast_date.isoformat(),
            "avg_retention": round(avg_retention * 100, 1),
            "words_to_review": await _count_words_due_on_date(db, user_id, forecast_date),
        })

    return forecasts


async def _count_words_due_on_date(
    db: AsyncSession,
    user_id: int,
    target_date: date,
) -> int:
    """计算某天到期的复习词汇数"""
    result = await db.execute(
        select(func.count()).select_from(UserWord).where(
            UserWord.user_id == user_id,
            UserWord.status > 0,
            UserWord.next_review_at == target_date,
        )
    )
    return result.scalar() or 0


async def suggest_learning_schedule(
    db: AsyncSession,
    user_id: int,
    available_minutes: int,
) -> dict[str, Any]:
    """
    根据可用时间建议学习计划

    Args:
        db: 数据库会话
        user_id: 用户ID
        available_minutes: 可用学习时间（分钟）

    Returns:
        建议的学习计划
    """
    # 每个词汇平均30秒
    words_per_minute = 2
    max_words = available_minutes * words_per_minute

    # 获取待学习词汇
    new_words = await _get_new_words(db, user_id, max_words // 2)
    review_words = await _get_review_words(db, user_id, max_words)

    # 计算实际可学习数量
    total_available = len(new_words) + len(review_words)
    actual_words = min(total_available, max_words)

    return {
        "available_minutes": available_minutes,
        "suggested_new_words": min(len(new_words), actual_words // 3),
        "suggested_review_words": min(len(review_words), actual_words * 2 // 3),
        "estimated_completion_minutes": actual_words // words_per_minute,
    }