"""SM-2 间隔重复算法模块

基于 SuperMemo 2 算法实现，用于计算最佳复习间隔时间。

SM-2 算法核心参数：
- quality: 用户回答质量评分 (0-5)
- easiness_factor: 难度因子，影响复习间隔
- interval: 复习间隔（天）
- repetitions: 连续正确次数

评分标准：
- 5: 完美回答，毫不费力
- 4: 正确回答，稍有犹豫
- 3: 正确回答，但很费力
- 2: 错误回答，但记得一些
- 1: 错误回答，有印象
- 0: 完全不记得
"""

from dataclasses import dataclass
from datetime import date, timedelta
from enum import IntEnum


class AnswerQuality(IntEnum):
    """回答质量评分"""
    COMPLETE_BLACKOUT = 0      # 完全不记得
    INCORRECT_REMEMBER = 1     # 错误但记得一些
    INCORRECT_EASY = 2         # 错误但容易记起
    DIFFICULT = 3              # 正确但费力
    HESITANT = 4               # 正确但犹豫
    PERFECT = 5                # 完美回答


@dataclass
class SM2Result:
    """SM-2 算法计算结果"""
    easiness_factor: float
    interval: int
    repetitions: int
    next_review_date: date
    is_mastered: bool = False


# 算法常量
MIN_EASINESS_FACTOR = 1.3
DEFAULT_EASINESS_FACTOR = 2.5
MASTERED_REPETITIONS_THRESHOLD = 3
MASTERED_MASTERY_THRESHOLD = 0.8


def calculate_sm2(
    quality: int,
    easiness_factor: float = DEFAULT_EASINESS_FACTOR,
    interval: int = 0,
    repetitions: int = 0,
    mastery_level: float = 0.0,
) -> SM2Result:
    """
    计算 SM-2 算法参数和下次复习时间

    Args:
        quality: 用户回答质量评分 (0-5)
        easiness_factor: 当前难度因子 (默认 2.5)
        interval: 当前复习间隔（天）
        repetitions: 连续正确次数
        mastery_level: 当前掌握度 (0-1)

    Returns:
        SM2Result: 包含新的算法参数和下次复习日期
    """
    # 参数验证
    quality = max(0, min(5, quality))
    easiness_factor = max(MIN_EASINESS_FACTOR, easiness_factor)

    if quality >= 3:
        # 回答正确 (quality >= 3)
        new_repetitions = repetitions + 1

        if repetitions == 0:
            # 第一次正确，间隔1天
            new_interval = 1
        elif repetitions == 1:
            # 第二次正确，间隔6天
            new_interval = 6
        else:
            # 后续正确，间隔 = 旧间隔 × 难度因子
            new_interval = round(interval * easiness_factor)
    else:
        # 回答错误 (quality < 3)
        new_repetitions = 0
        new_interval = 1

    # 计算新的难度因子
    # EF' = EF + (0.1 - (5 - q) * (0.08 + (5 - q) * 0.02))
    new_easiness_factor = easiness_factor + (
        0.1 - (5 - quality) * (0.08 + (5 - quality) * 0.02)
    )
    new_easiness_factor = max(MIN_EASINESS_FACTOR, new_easiness_factor)

    # 计算下次复习日期
    next_review_date = date.today() + timedelta(days=new_interval)

    # 判断是否已掌握
    is_mastered = (
        new_repetitions >= MASTERED_REPETITIONS_THRESHOLD and
        mastery_level >= MASTERED_MASTERY_THRESHOLD
    )

    return SM2Result(
        easiness_factor=round(new_easiness_factor, 2),
        interval=new_interval,
        repetitions=new_repetitions,
        next_review_date=next_review_date,
        is_mastered=is_mastered,
    )


def calculate_mastery_level(
    current_mastery: float,
    quality: int,
    is_correct: bool,
) -> float:
    """
    计算新的掌握度

    Args:
        current_mastery: 当前掌握度 (0-1)
        quality: 回答质量 (0-5)
        is_correct: 是否正确

    Returns:
        新的掌握度 (0-1)
    """
    if is_correct:
        # 根据回答质量调整增长幅度
        increment = 0.05 + (quality - 3) * 0.025  # 0.05 ~ 0.1
        new_mastery = current_mastery + increment
    else:
        # 错误时降低掌握度
        decrement = 0.1 - quality * 0.015  # 0.1 ~ 0.025
        new_mastery = current_mastery - max(0.05, decrement)

    return max(0.0, min(1.0, new_mastery))


def get_review_priority(
    days_overdue: int,
    easiness_factor: float,
    repetitions: int,
) -> float:
    """
    计算复习优先级

    Args:
        days_overdue: 超期天数（负数表示还没到期）
        easiness_factor: 难度因子
        repetitions: 复习次数

    Returns:
        优先级分数（越高越优先）
    """
    if days_overdue <= 0:
        return 0.0

    # 超期天数权重
    overdue_score = min(days_overdue * 2, 30)

    # 难度因子权重（越难越优先）
    difficulty_score = (3.0 - easiness_factor) * 10

    # 复习次数权重（复习次数少越优先）
    repetition_score = max(0, 10 - repetitions * 2)

    return overdue_score + difficulty_score + repetition_score


def estimate_retention(
    days_since_review: int,
    easiness_factor: float,
) -> float:
    """
    估算记忆保持率

    基于指数遗忘曲线: R = e^(-t/S)
    其中 t 为经过天数，S 为稳定性（与难度因子相关）

    Args:
        days_since_review: 距离上次复习的天数
        easiness_factor: 难度因子

    Returns:
        估算的记忆保持率 (0-1)
    """
    import math

    # 稳定性估算（难度因子越高，稳定性越高）
    stability = easiness_factor * 10

    if stability <= 0:
        return 0.0

    retention = math.exp(-days_since_review / stability)
    return max(0.0, min(1.0, retention))