"""成就服务"""

import json
from datetime import datetime
from pathlib import Path
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.learning import Achievement, UserAchievement, DailyStats, UserWord


async def load_achievements_data() -> list[dict]:
    """加载成就定义数据"""
    data_path = Path(__file__).parent.parent / "data" / "achievements.json"
    if data_path.exists():
        with open(data_path, "r", encoding="utf-8") as f:
            return json.load(f)
    return []


async def get_all_achievements(db: AsyncSession, user_id: int) -> list[dict[str, Any]]:
    """获取所有成就（包含解锁状态）"""
    # 获取所有成就
    result = await db.execute(select(Achievement).order_by(Achievement.points.desc()))
    achievements = list(result.scalars().all())

    # 如果数据库没有成就数据，使用预定义数据
    if not achievements:
        predefined = await load_achievements_data()
        for ach_data in predefined:
            ach = Achievement(**ach_data)
            db.add(ach)
        await db.flush()

        result = await db.execute(select(Achievement).order_by(Achievement.points.desc()))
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
    """检查并解锁新成就"""
    from app.services.learning import get_learning_stats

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
        elif ach.condition_type == "mastered_words":
            should_unlock = stats["mastered_words"] >= ach.condition_value
        elif ach.condition_type == "total_time":
            # condition_value 以小时为单位
            should_unlock = stats["total_study_time"] >= ach.condition_value * 3600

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


async def get_achievement_progress(db: AsyncSession, user_id: int) -> dict[str, Any]:
    """获取成就进度"""
    from app.services.learning import get_learning_stats

    stats = await get_learning_stats(db, user_id)

    # 获取所有成就
    result = await db.execute(select(Achievement))
    achievements = list(result.scalars().all())

    # 获取已解锁成就
    unlocked_result = await db.execute(
        select(UserAchievement).where(UserAchievement.user_id == user_id)
    )
    unlocked_ids = {ua.achievement_id for ua in unlocked_result.scalars().all()}

    progress_data = []
    total_points = 0
    earned_points = 0

    for ach in achievements:
        total_points += ach.points
        if ach.id in unlocked_ids:
            earned_points += ach.points
            current = ach.condition_value
            target = ach.condition_value
        else:
            # 计算当前进度
            if ach.condition_type == "words_learned":
                current = stats["total_words"]
            elif ach.condition_type == "days_streak":
                current = stats["current_streak"]
            elif ach.condition_type == "accuracy":
                current = stats["accuracy"]
            elif ach.condition_type == "mastered_words":
                current = stats["mastered_words"]
            else:
                current = 0
            target = ach.condition_value

        progress_percentage = min(100, (current / target * 100)) if target > 0 else 0

        progress_data.append({
            "code": ach.code,
            "name": ach.name,
            "current": current,
            "target": target,
            "progress_percentage": round(progress_percentage, 1),
            "unlocked": ach.id in unlocked_ids,
        })

    return {
        "total_achievements": len(achievements),
        "unlocked_count": len(unlocked_ids),
        "total_points": total_points,
        "earned_points": earned_points,
        "progress": progress_data,
    }