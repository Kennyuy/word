"""学习服务模块"""

from datetime import date, datetime, timedelta
from typing import Any

from sqlalchemy import and_, func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.learning import (
    Achievement,
    DailyStats,
    LearningRecord,
    UserAchievement,
    UserWord,
)
from app.models.word import Word
from app.schemas.learning import LearningRecordCreate


async def get_user_word(db: AsyncSession, user_id: int, word_id: int) -> UserWord | None:
    """获取用户词汇学习状态"""
    result = await db.execute(
        select(UserWord).where(
            UserWord.user_id == user_id,
            UserWord.word_id == word_id,
        )
    )
    return result.scalar_one_or_none()


async def get_today_new_words(
    db: AsyncSession,
    user_id: int,
    book_id: int | None = None,
    limit: int = 20,
) -> list[UserWord]:
    """获取今日新词"""
    query = (
        select(UserWord)
        .options(selectinload(UserWord.word).selectinload(Word.definitions))
        .where(
            UserWord.user_id == user_id,
            UserWord.status == 0,  # 新词
        )
        .limit(limit)
    )
    result = await db.execute(query)
    return list(result.scalars().all())


async def get_today_review_words(
    db: AsyncSession,
    user_id: int,
    book_id: int | None = None,
    limit: int = 50,
) -> list[UserWord]:
    """获取今日待复习词汇"""
    today = date.today()
    query = (
        select(UserWord)
        .options(selectinload(UserWord.word).selectinload(Word.definitions))
        .where(
            UserWord.user_id == user_id,
            UserWord.status == 1,  # 学习中
            UserWord.next_review_at <= today,
        )
        .limit(limit)
    )
    result = await db.execute(query)
    return list(result.scalars().all())


async def create_user_word(db: AsyncSession, user_id: int, word_id: int) -> UserWord:
    """创建用户词汇学习记录"""
    user_word = UserWord(
        user_id=user_id,
        word_id=word_id,
        status=0,
    )
    db.add(user_word)
    await db.flush()
    await db.refresh(user_word)
    return user_word


def calculate_sm2(
    quality: int,
    easiness_factor: float,
    interval: int,
    repetitions: int,
) -> tuple[float, int, int]:
    """
    SM-2算法计算下次复习时间

    Args:
        quality: 用户回答质量 0-5
        easiness_factor: 当前难度因子
        interval: 当前复习间隔
        repetitions: 连续正确次数

    Returns:
        (新难度因子, 新间隔, 新连续正确次数)
    """
    if quality >= 3:
        # 回答正确
        if repetitions == 0:
            new_interval = 1
        elif repetitions == 1:
            new_interval = 6
        else:
            new_interval = round(interval * easiness_factor)

        new_repetitions = repetitions + 1
    else:
        # 回答错误
        new_interval = 1
        new_repetitions = 0

    # 更新难度因子
    new_easiness_factor = easiness_factor + (0.1 - (5 - quality) * (0.08 + (5 - quality) * 0.02))
    new_easiness_factor = max(1.3, new_easiness_factor)

    return new_easiness_factor, new_interval, new_repetitions


async def submit_review(
    db: AsyncSession,
    user_id: int,
    record_data: LearningRecordCreate,
) -> tuple[LearningRecord, UserWord]:
    """提交复习结果"""
    # 获取或创建用户词汇记录
    user_word = await get_user_word(db, user_id, record_data.word_id)
    if not user_word:
        user_word = await create_user_word(db, user_id, record_data.word_id)

    # 计算SM-2参数
    new_ef, new_interval, new_reps = calculate_sm2(
        record_data.quality,
        user_word.easiness_factor,
        user_word.interval,
        user_word.repetitions,
    )

    # 更新用户词汇状态
    user_word.easiness_factor = new_ef
    user_word.interval = new_interval
    user_word.repetitions = new_reps
    user_word.last_review_at = datetime.utcnow()

    if record_data.is_correct:
        user_word.mastery_level = min(1.0, user_word.mastery_level + 0.1)
    else:
        user_word.mastery_level = max(0.0, user_word.mastery_level - 0.1)

    # 更新状态和下次复习时间
    if user_word.status == 0:
        user_word.status = 1
        user_word.first_learned_at = datetime.utcnow()

    if new_reps >= 3 and user_word.mastery_level >= 0.8:
        user_word.status = 2  # 已掌握

    # 计算下次复习日期
    user_word.next_review_at = date.today() + timedelta(days=new_interval)

    # 创建学习记录
    record = LearningRecord(
        user_id=user_id,
        word_id=record_data.word_id,
        is_correct=record_data.is_correct,
        response_time=record_data.response_time,
        quality=record_data.quality,
        mode=record_data.mode,
    )
    db.add(record)

    # 更新每日统计
    await update_daily_stats(db, user_id, record_data.is_correct)

    await db.flush()
    await db.refresh(record)

    return record, user_word


async def update_daily_stats(db: AsyncSession, user_id: int, is_correct: bool) -> DailyStats:
    """更新每日统计"""
    today = date.today()

    result = await db.execute(
        select(DailyStats).where(
            DailyStats.user_id == user_id,
            DailyStats.date == today,
        )
    )
    stats = result.scalar_one_or_none()

    if not stats:
        stats = DailyStats(
            user_id=user_id,
            date=today,
            words_learned=0,
            words_reviewed=1,
            words_correct=1 if is_correct else 0,
            words_wrong=0 if is_correct else 1,
        )
        db.add(stats)
    else:
        stats.words_reviewed += 1
        if is_correct:
            stats.words_correct += 1
        else:
            stats.words_wrong += 1

    await db.flush()
    await db.refresh(stats)
    return stats


async def get_daily_stats(db: AsyncSession, user_id: int, target_date: date | None = None) -> DailyStats | None:
    """获取指定日期的统计"""
    target = target_date or date.today()
    result = await db.execute(
        select(DailyStats).where(
            DailyStats.user_id == user_id,
            DailyStats.date == target,
        )
    )
    return result.scalar_one_or_none()


async def get_calendar(
    db: AsyncSession,
    user_id: int,
    year: int,
    month: int,
) -> list[DailyStats]:
    """获取月度打卡日历"""
    start_date = date(year, month, 1)
    if month == 12:
        end_date = date(year + 1, 1, 1) - timedelta(days=1)
    else:
        end_date = date(year, month + 1, 1) - timedelta(days=1)

    result = await db.execute(
        select(DailyStats)
        .where(
            DailyStats.user_id == user_id,
            DailyStats.date >= start_date,
            DailyStats.date <= end_date,
        )
        .order_by(DailyStats.date)
    )
    return list(result.scalars().all())


async def get_learning_stats(db: AsyncSession, user_id: int) -> dict[str, Any]:
    """获取学习统计汇总"""
    from sqlalchemy import case

    # 总词汇数和各状态数量
    total_result = await db.execute(
        select(
            func.count().label("total"),
            func.sum(case((UserWord.status == 2, 1), else_=0)).label("mastered"),
            func.sum(case((UserWord.status == 1, 1), else_=0)).label("learning"),
            func.sum(case((UserWord.status == 0, 1), else_=0)).label("new"),
        ).where(UserWord.user_id == user_id)
    )
    row = total_result.one()

    # 总学习天数
    days_result = await db.execute(
        select(func.count(func.distinct(DailyStats.date))).where(DailyStats.user_id == user_id)
    )
    total_days = days_result.scalar() or 0

    # 总学习时间
    time_result = await db.execute(
        select(func.sum(DailyStats.study_time)).where(DailyStats.user_id == user_id)
    )
    total_time = time_result.scalar() or 0

    # 连续学习天数
    streak = await calculate_streak(db, user_id)

    # 正确率
    accuracy_result = await db.execute(
        select(
            func.sum(DailyStats.words_correct).label("correct"),
            func.sum(DailyStats.words_reviewed).label("total"),
        ).where(DailyStats.user_id == user_id)
    )
    acc_row = accuracy_result.one()
    accuracy = (acc_row.correct / acc_row.total * 100) if acc_row.total and acc_row.total > 0 else 0

    return {
        "total_words": row.total or 0,
        "mastered_words": row.mastered or 0,
        "learning_words": row.learning or 0,
        "new_words": row.new or 0,
        "total_study_time": total_time,
        "total_days": total_days,
        "current_streak": streak["current"],
        "longest_streak": streak["longest"],
        "accuracy": round(accuracy, 1),
    }


async def calculate_streak(db: AsyncSession, user_id: int) -> dict[str, int]:
    """计算连续学习天数"""
    result = await db.execute(
        select(DailyStats.date)
        .where(DailyStats.user_id == user_id)
        .order_by(DailyStats.date.desc())
    )
    dates = [row[0] for row in result.all()]

    if not dates:
        return {"current": 0, "longest": 0}

    current_streak = 0
    longest_streak = 0
    temp_streak = 1

    today = date.today()
    yesterday = today - timedelta(days=1)

    # 计算当前连续天数
    if dates[0] == today or dates[0] == yesterday:
        current_streak = 1
        expected = dates[0] - timedelta(days=1)
        for d in dates[1:]:
            if d == expected:
                current_streak += 1
                expected = expected - timedelta(days=1)
            else:
                break

    # 计算最长连续天数
    for i in range(1, len(dates)):
        if dates[i - 1] - dates[i] == timedelta(days=1):
            temp_streak += 1
        else:
            longest_streak = max(longest_streak, temp_streak)
            temp_streak = 1
    longest_streak = max(longest_streak, temp_streak)

    return {"current": current_streak, "longest": longest_streak}


async def get_achievements(db: AsyncSession, user_id: int) -> list[dict[str, Any]]:
    """获取成就列表"""
    # 获取所有成就
    result = await db.execute(select(Achievement).order_by(Achievement.id))
    achievements = list(result.scalars().all())

    # 获取用户已解锁成就
    unlocked_result = await db.execute(
        select(UserAchievement).where(UserAchievement.user_id == user_id)
    )
    unlocked = {ua.achievement_id: ua for ua in unlocked_result.scalars().all()}

    achievements_list = []
    for ach in achievements:
        ach_dict = {
            "id": ach.id,
            "code": ach.code,
            "name": ach.name,
            "description": ach.description,
            "icon": ach.icon,
            "points": ach.points,
            "unlocked": ach.id in unlocked,
            "unlocked_at": unlocked[ach.id].unlocked_at if ach.id in unlocked else None,
        }
        achievements_list.append(ach_dict)

    return achievements_list


async def check_and_unlock_achievements(db: AsyncSession, user_id: int) -> list[Achievement]:
    """检查并解锁成就"""
    stats = await get_learning_stats(db, user_id)
    unlocked = []

    # 获取所有成就
    result = await db.execute(select(Achievement))
    achievements = list(result.scalars().all())

    for ach in achievements:
        # 检查是否已解锁
        existing = await db.execute(
            select(UserAchievement).where(
                UserAchievement.user_id == user_id,
                UserAchievement.achievement_id == ach.id,
            )
        )
        if existing.scalar_one_or_none():
            continue

        # 检查解锁条件
        should_unlock = False
        if ach.condition_type == "words_learned":
            should_unlock = stats["total_words"] >= ach.condition_value
        elif ach.condition_type == "days_streak":
            should_unlock = stats["current_streak"] >= ach.condition_value
        elif ach.condition_type == "accuracy":
            should_unlock = stats["accuracy"] >= ach.condition_value

        if should_unlock:
            user_achievement = UserAchievement(
                user_id=user_id,
                achievement_id=ach.id,
            )
            db.add(user_achievement)
            unlocked.append(ach)

    if unlocked:
        await db.flush()

    return unlocked


async def get_learning_curve(
    db: AsyncSession,
    user_id: int,
    days: int = 30,
) -> list[dict[str, Any]]:
    """获取学习曲线数据

    Args:
        db: 数据库会话
        user_id: 用户ID
        days: 获取最近多少天的数据

    Returns:
        学习曲线数据列表，每天包含日期、学习词汇数、复习词汇数、正确率
    """
    from datetime import timedelta

    start_date = date.today() - timedelta(days=days)

    result = await db.execute(
        select(DailyStats)
        .where(
            DailyStats.user_id == user_id,
            DailyStats.date >= start_date,
        )
        .order_by(DailyStats.date)
    )
    stats = list(result.scalars().all())

    curve_data = []
    for stat in stats:
        accuracy = 0.0
        if stat.words_reviewed > 0:
            accuracy = round(stat.words_correct / stat.words_reviewed * 100, 1)

        curve_data.append({
            "date": stat.date.isoformat(),
            "words_learned": stat.words_learned,
            "words_reviewed": stat.words_reviewed,
            "accuracy": accuracy,
            "study_time": stat.study_time,
        })

    return curve_data


async def get_weekly_stats(db: AsyncSession, user_id: int) -> dict[str, Any]:
    """获取本周学习统计"""
    from datetime import timedelta

    today = date.today()
    week_start = today - timedelta(days=today.weekday())  # 本周一

    result = await db.execute(
        select(
            func.sum(DailyStats.words_learned).label("total_learned"),
            func.sum(DailyStats.words_reviewed).label("total_reviewed"),
            func.sum(DailyStats.words_correct).label("total_correct"),
            func.sum(DailyStats.study_time).label("total_time"),
            func.count().label("active_days"),
        ).where(
            DailyStats.user_id == user_id,
            DailyStats.date >= week_start,
        )
    )
    row = result.one()

    accuracy = 0.0
    if row.total_reviewed and row.total_reviewed > 0:
        accuracy = round(row.total_correct / row.total_reviewed * 100, 1)

    return {
        "total_learned": row.total_learned or 0,
        "total_reviewed": row.total_reviewed or 0,
        "accuracy": accuracy,
        "total_time": row.total_time or 0,
        "active_days": row.active_days or 0,
        "daily_goal": 20,
        "goal_achieved_days": 0,
    }


async def get_monthly_stats(db: AsyncSession, user_id: int) -> dict[str, Any]:
    """获取本月学习统计"""
    today = date.today()
    month_start = date(today.year, today.month, 1)

    result = await db.execute(
        select(
            func.sum(DailyStats.words_learned).label("total_learned"),
            func.sum(DailyStats.words_reviewed).label("total_reviewed"),
            func.sum(DailyStats.words_correct).label("total_correct"),
            func.sum(DailyStats.study_time).label("total_time"),
            func.count().label("active_days"),
        ).where(
            DailyStats.user_id == user_id,
            DailyStats.date >= month_start,
        )
    )
    row = result.one()

    accuracy = 0.0
    if row.total_reviewed and row.total_reviewed > 0:
        accuracy = round(row.total_correct / row.total_reviewed * 100, 1)

    return {
        "total_learned": row.total_learned or 0,
        "total_reviewed": row.total_reviewed or 0,
        "accuracy": accuracy,
        "total_time": row.total_time or 0,
        "active_days": row.active_days or 0,
    }


async def get_learning_curve(
    db: AsyncSession,
    user_id: int,
    days: int = 30,
) -> list[dict[str, Any]]:
    """获取学习曲线数据

    Args:
        db: 数据库会话
        user_id: 用户ID
        days: 获取最近多少天的数据

    Returns:
        学习曲线数据列表，每天包含日期、学习词汇数、复习词汇数、正确率
    """
    from datetime import timedelta

    start_date = date.today() - timedelta(days=days)

    result = await db.execute(
        select(DailyStats)
        .where(
            DailyStats.user_id == user_id,
            DailyStats.date >= start_date,
        )
        .order_by(DailyStats.date)
    )
    stats = list(result.scalars().all())

    curve_data = []
    for stat in stats:
        accuracy = 0.0
        if stat.words_reviewed > 0:
            accuracy = round(stat.words_correct / stat.words_reviewed * 100, 1)

        curve_data.append({
            "date": stat.date.isoformat(),
            "words_learned": stat.words_learned,
            "words_reviewed": stat.words_reviewed,
            "accuracy": accuracy,
            "study_time": stat.study_time,
        })

    return curve_data


async def get_weekly_stats(db: AsyncSession, user_id: int) -> dict[str, Any]:
    """获取本周学习统计"""
    from datetime import timedelta

    today = date.today()
    week_start = today - timedelta(days=today.weekday())  # 本周一

    result = await db.execute(
        select(
            func.sum(DailyStats.words_learned).label("total_learned"),
            func.sum(DailyStats.words_reviewed).label("total_reviewed"),
            func.sum(DailyStats.words_correct).label("total_correct"),
            func.sum(DailyStats.study_time).label("total_time"),
            func.count().label("active_days"),
        ).where(
            DailyStats.user_id == user_id,
            DailyStats.date >= week_start,
        )
    )
    row = result.one()

    accuracy = 0.0
    if row.total_reviewed and row.total_reviewed > 0:
        accuracy = round(row.total_correct / row.total_reviewed * 100, 1)

    return {
        "total_learned": row.total_learned or 0,
        "total_reviewed": row.total_reviewed or 0,
        "accuracy": accuracy,
        "total_time": row.total_time or 0,
        "active_days": row.active_days or 0,
        "daily_goal": 20,
        "goal_achieved_days": 0,
    }


async def get_monthly_stats(db: AsyncSession, user_id: int) -> dict[str, Any]:
    """获取本月学习统计"""
    today = date.today()
    month_start = date(today.year, today.month, 1)

    result = await db.execute(
        select(
            func.sum(DailyStats.words_learned).label("total_learned"),
            func.sum(DailyStats.words_reviewed).label("total_reviewed"),
            func.sum(DailyStats.words_correct).label("total_correct"),
            func.sum(DailyStats.study_time).label("total_time"),
            func.count().label("active_days"),
        ).where(
            DailyStats.user_id == user_id,
            DailyStats.date >= month_start,
        )
    )
    row = result.one()

    accuracy = 0.0
    if row.total_reviewed and row.total_reviewed > 0:
        accuracy = round(row.total_correct / row.total_reviewed * 100, 1)

    return {
        "total_learned": row.total_learned or 0,
        "total_reviewed": row.total_reviewed or 0,
        "accuracy": accuracy,
        "total_time": row.total_time or 0,
        "active_days": row.active_days or 0,
    }