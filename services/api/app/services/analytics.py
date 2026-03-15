"""数据分析服务"""

from datetime import date, timedelta
from typing import Any

from sqlalchemy import and_, case, func, select, extract
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.learning import DailyStats, LearningRecord, UserWord, UserAchievement
from app.models.word import Word


async def get_yearly_stats(db: AsyncSession, user_id: int) -> dict[str, Any]:
    """获取年度统计"""
    today = date.today()
    year_start = date(today.year, 1, 1)

    result = await db.execute(
        select(
            func.sum(DailyStats.words_learned).label("total_learned"),
            func.sum(DailyStats.words_reviewed).label("total_reviewed"),
            func.sum(DailyStats.words_correct).label("total_correct"),
            func.sum(DailyStats.words_wrong).label("total_wrong"),
            func.sum(DailyStats.study_time).label("total_time"),
            func.count().label("active_days"),
        ).where(
            DailyStats.user_id == user_id,
            DailyStats.date >= year_start,
        )
    )
    row = result.one()

    # 获取本年新增词汇数
    words_result = await db.execute(
        select(func.count()).where(
            UserWord.user_id == user_id,
            UserWord.first_learned_at >= year_start,
        )
    )
    total_words_added = words_result.scalar() or 0

    # 获取已掌握词汇数
    mastered_result = await db.execute(
        select(func.count()).where(
            UserWord.user_id == user_id,
            UserWord.status == 2,
            UserWord.first_learned_at >= year_start,
        )
    )
    mastered_words = mastered_result.scalar() or 0

    accuracy = 0.0
    total_reviewed = row.total_reviewed or 0
    if total_reviewed > 0:
        accuracy = round((row.total_correct or 0) / total_reviewed * 100, 1)

    return {
        "year": today.year,
        "total_learned": row.total_learned or 0,
        "total_reviewed": total_reviewed,
        "total_correct": row.total_correct or 0,
        "total_wrong": row.total_wrong or 0,
        "accuracy": accuracy,
        "total_time": row.total_time or 0,
        "active_days": row.active_days or 0,
        "total_words_added": total_words_added,
        "mastered_words": mastered_words,
    }


async def get_vocabulary_growth(
    db: AsyncSession,
    user_id: int,
    period: str = "month",
) -> list[dict[str, Any]]:
    """获取词汇增长趋势"""
    days_map = {"week": 7, "month": 30, "year": 365}
    days = days_map.get(period, 30)
    start_date = date.today() - timedelta(days=days)

    # 获取每日学习记录
    stats_result = await db.execute(
        select(DailyStats)
        .where(
            DailyStats.user_id == user_id,
            DailyStats.date >= start_date,
        )
        .order_by(DailyStats.date)
    )
    stats = list(stats_result.scalars().all())

    # 获取累计词汇数
    growth_data = []
    cumulative_total = 0
    cumulative_mastered = 0

    for stat in stats:
        # 计算截至当天的总词汇数
        total_result = await db.execute(
            select(func.count()).where(
                UserWord.user_id == user_id,
                UserWord.first_learned_at <= stat.date,
            )
        )
        total_words = total_result.scalar() or 0

        mastered_result = await db.execute(
            select(func.count()).where(
                UserWord.user_id == user_id,
                UserWord.status == 2,
                UserWord.first_learned_at <= stat.date,
            )
        )
        mastered_words = mastered_result.scalar() or 0

        growth_data.append({
            "date": stat.date.isoformat(),
            "total_words": total_words,
            "new_words": stat.words_learned,
            "mastered_words": mastered_words,
        })

    return growth_data


async def get_accuracy_distribution(
    db: AsyncSession,
    user_id: int,
) -> dict[str, Any]:
    """获取正确率分布"""
    # 按学习模式分组
    mode_result = await db.execute(
        select(
            LearningRecord.mode,
            func.count().label("total"),
            func.sum(case((LearningRecord.is_correct == True, 1), else_=0)).label("correct"),
        ).where(LearningRecord.user_id == user_id)
        .group_by(LearningRecord.mode)
    )
    mode_rows = mode_result.all()

    by_mode = {}
    for row in mode_rows:
        accuracy = round(row.correct / row.total * 100, 1) if row.total > 0 else 0
        by_mode[row.mode] = accuracy

    # 按时间段分组（早晨6-12，下午12-18，晚上18-24，深夜0-6）
    time_result = await db.execute(
        select(
            LearningRecord.is_correct,
            extract("hour", LearningRecord.created_at).label("hour"),
        ).where(LearningRecord.user_id == user_id)
    )
    time_rows = time_result.all()

    time_slots = {
        "morning": {"total": 0, "correct": 0},  # 6-12
        "afternoon": {"total": 0, "correct": 0},  # 12-18
        "evening": {"total": 0, "correct": 0},  # 18-24
        "night": {"total": 0, "correct": 0},  # 0-6
    }

    for row in time_rows:
        hour = int(row.hour)
        if 6 <= hour < 12:
            slot = "morning"
        elif 12 <= hour < 18:
            slot = "afternoon"
        elif 18 <= hour < 24:
            slot = "evening"
        else:
            slot = "night"

        time_slots[slot]["total"] += 1
        if row.is_correct:
            time_slots[slot]["correct"] += 1

    by_time = {}
    for slot, data in time_slots.items():
        by_time[slot] = round(data["correct"] / data["total"] * 100, 1) if data["total"] > 0 else 0

    # 总体正确率
    overall_result = await db.execute(
        select(
            func.count().label("total"),
            func.sum(case((LearningRecord.is_correct == True, 1), else_=0)).label("correct"),
        ).where(LearningRecord.user_id == user_id)
    )
    overall_row = overall_result.one()
    overall = round(overall_row.correct / overall_row.total * 100, 1) if overall_row.total > 0 else 0

    return {
        "by_mode": by_mode,
        "by_time": by_time,
        "overall": overall,
    }


async def get_study_time_distribution(
    db: AsyncSession,
    user_id: int,
) -> dict[str, Any]:
    """获取学习时间分布"""
    # 按小时分布
    hour_result = await db.execute(
        select(
            extract("hour", LearningRecord.created_at).label("hour"),
            func.count().label("count"),
        ).where(LearningRecord.user_id == user_id)
        .group_by(extract("hour", LearningRecord.created_at))
    )
    hour_rows = hour_result.all()

    by_hour = {i: 0 for i in range(24)}
    for row in hour_rows:
        by_hour[int(row.hour)] = row.count

    # 按星期分布
    dow_result = await db.execute(
        select(
            extract("dow", LearningRecord.created_at).label("dow"),
            func.count().label("count"),
        ).where(LearningRecord.user_id == user_id)
        .group_by(extract("dow", LearningRecord.created_at))
    )
    dow_rows = dow_result.all()

    # PostgreSQL dow: 0=周日, 1=周一...
    by_day_of_week = {i: 0 for i in range(7)}
    for row in dow_rows:
        by_day_of_week[int(row.dow)] = row.count

    # 找出峰值
    peak_hour = max(by_hour, key=by_hour.get) if any(by_hour.values()) else 0
    peak_day = max(by_day_of_week, key=by_day_of_week.get) if any(by_day_of_week.values()) else 0

    return {
        "by_hour": by_hour,
        "by_day_of_week": by_day_of_week,
        "peak_hour": peak_hour,
        "peak_day": peak_day,
    }


async def get_learning_analytics(
    db: AsyncSession,
    user_id: int,
) -> dict[str, Any]:
    """获取学习分析洞察"""
    from app.services.learning import get_learning_stats, calculate_streak

    stats = await get_learning_stats(db, user_id)

    insights = []

    # 分析连续学习
    streak = await calculate_streak(db, user_id)
    if streak["current"] >= 7:
        insights.append({
            "type": "strength",
            "title": "学习连贯性强",
            "description": f"你已连续学习{streak['current']}天，保持这个势头！",
            "priority": 4,
        })
    elif streak["current"] == 0:
        insights.append({
            "type": "suggestion",
            "title": "开始今日学习",
            "description": "今天还没有学习记录，开始今日任务吧！",
            "priority": 5,
        })

    # 分析正确率
    accuracy = stats.get("accuracy", 0)
    if accuracy >= 90:
        insights.append({
            "type": "strength",
            "title": "记忆效果优秀",
            "description": f"你的正确率达到{accuracy}%，记忆效果非常好！",
            "priority": 4,
        })
    elif accuracy < 60 and stats.get("total_words", 0) > 10:
        insights.append({
            "type": "weakness",
            "title": "正确率偏低",
            "description": f"当前正确率{accuracy}%，建议放慢学习速度，加强理解。",
            "priority": 5,
        })

    # 分析词汇量
    total_words = stats.get("total_words", 0)
    mastered_words = stats.get("mastered_words", 0)
    if total_words > 0:
        mastery_rate = mastered_words / total_words * 100
        if mastery_rate > 70:
            insights.append({
                "type": "strength",
                "title": "掌握度良好",
                "description": f"已掌握{mastered_words}个词汇，掌握率{mastery_rate:.1f}%。",
                "priority": 3,
            })
        elif mastery_rate < 30 and total_words > 20:
            insights.append({
                "type": "suggestion",
                "title": "加强复习",
                "description": "已学词汇掌握率较低，建议增加复习频率。",
                "priority": 4,
            })

    # 获取最佳学习时间
    time_dist = await get_study_time_distribution(db, user_id)
    peak_hour = time_dist["peak_hour"]
    best_study_time = None
    if peak_hour > 0:
        if 6 <= peak_hour < 12:
            best_study_time = "早晨"
        elif 12 <= peak_hour < 18:
            best_study_time = "下午"
        elif 18 <= peak_hour < 24:
            best_study_time = "晚上"
        else:
            best_study_time = "深夜"

    # 获取困难词汇
    struggling_result = await db.execute(
        select(
            Word.word,
            func.count().label("wrong_count"),
        )
        .select_from(LearningRecord)
        .join(Word, LearningRecord.word_id == Word.id)
        .where(
            LearningRecord.user_id == user_id,
            LearningRecord.is_correct == False,
        )
        .group_by(Word.id)
        .order_by(func.count().desc())
        .limit(5)
    )
    struggling_words = [
        {"word": row.word, "wrong_count": row.wrong_count}
        for row in struggling_result.all()
    ]

    # 综合评分计算
    score = 0
    if streak["current"] >= 7:
        score += 20
    elif streak["current"] >= 3:
        score += 10

    if accuracy >= 80:
        score += 30
    elif accuracy >= 60:
        score += 20
    elif accuracy >= 40:
        score += 10

    if total_words >= 100:
        score += 20
    elif total_words >= 50:
        score += 15
    elif total_words >= 20:
        score += 10

    if mastered_words >= 50:
        score += 30
    elif mastered_words >= 20:
        score += 20
    elif mastered_words >= 10:
        score += 10

    # 生成建议
    recommendations = []
    if streak["current"] == 0:
        recommendations.append("今天开始学习，保持连续记录")
    if accuracy < 70:
        recommendations.append("尝试使用不同的学习模式提高记忆效果")
    if stats.get("new_words", 0) > 50:
        recommendations.append("新词较多，建议分批学习")

    # 强项领域
    strong_areas = []
    if accuracy >= 80:
        strong_areas.append("词汇记忆")
    if streak["longest"] >= 30:
        strong_areas.append("学习坚持")
    if mastered_words >= total_words * 0.5 and total_words > 0:
        strong_areas.append("知识掌握")

    return {
        "overall_score": min(100, score),
        "insights": insights,
        "recommendations": recommendations,
        "best_study_time": best_study_time,
        "struggling_words": struggling_words,
        "strong_areas": strong_areas,
    }