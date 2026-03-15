"""排行榜服务"""

from datetime import date, timedelta
from typing import Any

from sqlalchemy import and_, case, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.learning import DailyStats, UserWord, UserAchievement
from app.models.user import User


async def get_leaderboard(
    db: AsyncSession,
    period: str = "weekly",
    type: str = "words",
    limit: int = 50,
) -> list[dict[str, Any]]:
    """获取排行榜"""
    today = date.today()

    # 计算时间范围
    if period == "daily":
        start_date = today
    elif period == "weekly":
        start_date = today - timedelta(days=today.weekday())
    else:  # monthly
        start_date = date(today.year, today.month, 1)

    if type == "words":
        # 按学习词汇数排行
        result = await db.execute(
            select(
                User.id.label("user_id"),
                User.username,
                User.avatar,
                func.sum(DailyStats.words_learned + DailyStats.words_reviewed).label("score"),
                func.sum(DailyStats.words_learned).label("words_learned"),
            )
            .select_from(DailyStats)
            .join(User, DailyStats.user_id == User.id)
            .where(DailyStats.date >= start_date)
            .group_by(User.id)
            .order_by(func.sum(DailyStats.words_learned + DailyStats.words_reviewed).desc())
            .limit(limit)
        )
        rows = result.all()

        entries = []
        for i, row in enumerate(rows, 1):
            entries.append({
                "rank": i,
                "user_id": row.user_id,
                "username": row.username,
                "avatar": row.avatar,
                "score": row.score or 0,
                "words_learned": row.words_learned or 0,
                "streak": 0,  # 需要单独计算
            })

    elif type == "streak":
        # 按连续学习天数排行
        users_result = await db.execute(select(User))
        users = users_result.scalars().all()

        streak_data = []
        for user in users:
            streak = await calculate_user_streak(db, user.id)
            streak_data.append({
                "user_id": user.id,
                "username": user.username,
                "avatar": user.avatar,
                "streak": streak,
                "score": streak,
            })

        streak_data.sort(key=lambda x: x["streak"], reverse=True)
        entries = []
        for i, data in enumerate(streak_data[:limit], 1):
            entries.append({
                "rank": i,
                "user_id": data["user_id"],
                "username": data["username"],
                "avatar": data["avatar"],
                "score": data["score"],
                "words_learned": 0,
                "streak": data["streak"],
            })

    else:  # accuracy
        # 按正确率排行（需要至少学习20个词汇）
        result = await db.execute(
            select(
                User.id.label("user_id"),
                User.username,
                User.avatar,
                func.sum(DailyStats.words_correct).label("correct"),
                func.sum(DailyStats.words_reviewed).label("total"),
            )
            .select_from(DailyStats)
            .join(User, DailyStats.user_id == User.id)
            .where(DailyStats.date >= start_date)
            .group_by(User.id)
            .having(func.sum(DailyStats.words_reviewed) >= 20)
        )
        rows = result.all()

        accuracy_data = []
        for row in rows:
            accuracy = (row.correct / row.total * 100) if row.total > 0 else 0
            accuracy_data.append({
                "user_id": row.user_id,
                "username": row.username,
                "avatar": row.avatar,
                "score": round(accuracy),
                "accuracy": accuracy,
            })

        accuracy_data.sort(key=lambda x: x["accuracy"], reverse=True)
        entries = []
        for i, data in enumerate(accuracy_data[:limit], 1):
            entries.append({
                "rank": i,
                "user_id": data["user_id"],
                "username": data["username"],
                "avatar": data["avatar"],
                "score": data["score"],
                "words_learned": 0,
                "streak": 0,
            })

    return entries


async def calculate_user_streak(db: AsyncSession, user_id: int) -> int:
    """计算用户连续学习天数"""
    result = await db.execute(
        select(DailyStats.date)
        .where(DailyStats.user_id == user_id)
        .order_by(DailyStats.date.desc())
    )
    dates = [row[0] for row in result.all()]

    if not dates:
        return 0

    today = date.today()
    yesterday = today - timedelta(days=1)

    if dates[0] != today and dates[0] != yesterday:
        return 0

    streak = 1
    expected = dates[0] - timedelta(days=1)
    for d in dates[1:]:
        if d == expected:
            streak += 1
            expected = expected - timedelta(days=1)
        else:
            break

    return streak


async def get_user_rank(
    db: AsyncSession,
    user_id: int,
    period: str = "weekly",
    type: str = "words",
) -> int | None:
    """获取用户排名"""
    entries = await get_leaderboard(db, period, type, limit=1000)

    for entry in entries:
        if entry["user_id"] == user_id:
            return entry["rank"]

    return None