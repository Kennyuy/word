"""学习报告生成服务"""

from datetime import date, timedelta
from typing import Any

from sqlalchemy import and_, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.learning import DailyStats, UserWord, LearningRecord
from app.models.word import Word


async def generate_weekly_report(db: AsyncSession, user_id: int) -> dict[str, Any]:
    """生成周学习报告"""
    today = date.today()
    week_start = today - timedelta(days=today.weekday())
    week_end = week_start + timedelta(days=6)

    # 获取本周统计
    stats_result = await db.execute(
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
    stats = stats_result.one()

    total_learned = stats.total_learned or 0
    total_reviewed = stats.total_reviewed or 0
    total_correct = stats.total_correct or 0
    accuracy = round(total_correct / total_reviewed * 100, 1) if total_reviewed > 0 else 0

    # 上周对比
    last_week_start = week_start - timedelta(days=7)
    last_week_result = await db.execute(
        select(
            func.sum(DailyStats.words_learned).label("total_learned"),
            func.sum(DailyStats.words_reviewed).label("total_reviewed"),
        ).where(
            DailyStats.user_id == user_id,
            DailyStats.date >= last_week_start,
            DailyStats.date < week_start,
        )
    )
    last_week = last_week_result.one()
    last_week_total = (last_week.total_learned or 0) + (last_week.total_reviewed or 0)
    current_total = total_learned + total_reviewed

    # 计算变化
    if last_week_total > 0:
        change_percentage = round((current_total - last_week_total) / last_week_total * 100, 1)
    else:
        change_percentage = 100 if current_total > 0 else 0

    # 生成亮点
    highlights = []
    if current_total > last_week_total:
        highlights.append(f"本周学习词汇比上周增加了{change_percentage}%")
    if accuracy >= 90:
        highlights.append(f"本周正确率达到{accuracy}%，表现优秀！")
    if stats.active_days and stats.active_days >= 5:
        highlights.append(f"本周坚持学习了{stats.active_days}天")

    # 生成建议
    suggestions = generate_suggestions(
        total_learned,
        total_reviewed,
        accuracy,
        stats.active_days or 0,
    )

    # 图表数据
    daily_result = await db.execute(
        select(DailyStats)
        .where(
            DailyStats.user_id == user_id,
            DailyStats.date >= week_start,
        )
        .order_by(DailyStats.date)
    )
    daily_stats = list(daily_result.scalars().all())

    charts = {
        "daily_words": [
            {
                "date": str(d.date),
                "words": d.words_learned + d.words_reviewed,
            }
            for d in daily_stats
        ],
        "accuracy_trend": [
            {
                "date": str(d.date),
                "accuracy": round(d.words_correct / d.words_reviewed * 100, 1) if d.words_reviewed > 0 else 0,
            }
            for d in daily_stats
        ],
    }

    return {
        "report_type": "weekly",
        "period_start": week_start,
        "period_end": week_end,
        "summary": {
            "total_words": current_total,
            "new_words": total_learned,
            "review_words": total_reviewed,
            "accuracy": accuracy,
            "study_time": stats.total_time or 0,
            "active_days": stats.active_days or 0,
            "change_from_last_week": change_percentage,
        },
        "highlights": highlights,
        "suggestions": suggestions,
        "charts": charts,
    }


async def generate_monthly_report(db: AsyncSession, user_id: int) -> dict[str, Any]:
    """生成月学习报告"""
    today = date.today()
    month_start = date(today.year, today.month, 1)
    month_end = date(today.year, today.month + 1, 1) - timedelta(days=1) if today.month < 12 else date(today.year, 12, 31)

    # 获取本月统计
    stats_result = await db.execute(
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
    stats = stats_result.one()

    total_learned = stats.total_learned or 0
    total_reviewed = stats.total_reviewed or 0
    total_correct = stats.total_correct or 0
    accuracy = round(total_correct / total_reviewed * 100, 1) if total_reviewed > 0 else 0

    # 本月新掌握的词汇
    mastered_result = await db.execute(
        select(func.count()).where(
            UserWord.user_id == user_id,
            UserWord.status == 2,
            UserWord.updated_at >= month_start,
        )
    )
    newly_mastered = mastered_result.scalar() or 0

    # 生成亮点
    highlights = []
    if total_learned + total_reviewed >= 100:
        highlights.append(f"本月累计学习{total_learned + total_reviewed}个词汇")
    if accuracy >= 80:
        highlights.append(f"本月正确率{accuracy}%，记忆效果良好")
    if newly_mastered >= 20:
        highlights.append(f"本月新掌握{newly_mastered}个词汇")

    # 生成建议
    suggestions = generate_suggestions(
        total_learned,
        total_reviewed,
        accuracy,
        stats.active_days or 0,
        monthly=True,
    )

    # 每日学习趋势
    daily_result = await db.execute(
        select(DailyStats)
        .where(
            DailyStats.user_id == user_id,
            DailyStats.date >= month_start,
        )
        .order_by(DailyStats.date)
    )
    daily_stats = list(daily_result.scalars().all())

    charts = {
        "daily_trend": [
            {
                "date": str(d.date),
                "words": d.words_learned + d.words_reviewed,
                "accuracy": round(d.words_correct / d.words_reviewed * 100, 1) if d.words_reviewed > 0 else 0,
            }
            for d in daily_stats
        ],
        "weekly_summary": generate_weekly_summary(daily_stats),
    }

    return {
        "report_type": "monthly",
        "period_start": month_start,
        "period_end": month_end,
        "summary": {
            "total_words": total_learned + total_reviewed,
            "new_words": total_learned,
            "review_words": total_reviewed,
            "accuracy": accuracy,
            "study_time": stats.total_time or 0,
            "active_days": stats.active_days or 0,
            "newly_mastered": newly_mastered,
        },
        "highlights": highlights,
        "suggestions": suggestions,
        "charts": charts,
    }


def generate_suggestions(
    total_learned: int,
    total_reviewed: int,
    accuracy: float,
    active_days: int,
    monthly: bool = False,
) -> list[str]:
    """生成学习建议"""
    suggestions = []

    period = "本月" if monthly else "本周"

    if accuracy < 60:
        suggestions.append(f"{period}正确率偏低，建议放慢学习速度，加强对每个词汇的理解")
    elif accuracy < 80:
        suggestions.append(f"正确率{accuracy}%还有提升空间，可以尝试不同的学习模式")

    if total_learned > total_reviewed * 2:
        suggestions.append("新学词汇较多，记得及时复习巩固")

    if active_days < 3 and not monthly:
        suggestions.append(f"{period}学习天数较少，建议每天坚持学习")
    elif active_days >= 5 and not monthly:
        suggestions.append("学习坚持得很好，继续保持！")

    if total_learned + total_reviewed < 50 and not monthly:
        suggestions.append("词汇量还可以增加，建议设置更高的每日目标")

    if not suggestions:
        suggestions.append("学习状态良好，继续保持！")

    return suggestions


def generate_weekly_summary(daily_stats: list[DailyStats]) -> list[dict]:
    """生成周汇总"""
    weeks = {}

    for stat in daily_stats:
        week_num = stat.date.isocalendar()[1]
        if week_num not in weeks:
            weeks[week_num] = {
                "words": 0,
                "correct": 0,
                "total": 0,
                "days": 0,
            }
        weeks[week_num]["words"] += stat.words_learned + stat.words_reviewed
        weeks[week_num]["correct"] += stat.words_correct
        weeks[week_num]["total"] += stat.words_reviewed
        weeks[week_num]["days"] += 1

    summary = []
    for week_num, data in sorted(weeks.items()):
        accuracy = round(data["correct"] / data["total"] * 100, 1) if data["total"] > 0 else 0
        summary.append({
            "week": week_num,
            "words": data["words"],
            "accuracy": accuracy,
            "active_days": data["days"],
        })

    return summary