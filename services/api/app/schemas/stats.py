"""统计相关Schema"""

from datetime import date, datetime

from pydantic import BaseModel


class WeeklyStatsResponse(BaseModel):
    """周统计响应"""

    week_start: date
    week_end: date
    total_learned: int
    total_reviewed: int
    total_correct: int
    total_wrong: int
    accuracy: float
    total_time: int  # 秒
    active_days: int
    daily_goal: int
    goal_achieved_days: int


class MonthlyStatsResponse(BaseModel):
    """月统计响应"""

    month: int
    year: int
    total_learned: int
    total_reviewed: int
    total_correct: int
    total_wrong: int
    accuracy: float
    total_time: int
    active_days: int
    daily_goal: int
    goal_achieved_days: int


class YearlyStatsResponse(BaseModel):
    """年统计响应"""

    year: int
    total_learned: int
    total_reviewed: int
    total_correct: int
    total_wrong: int
    accuracy: float
    total_time: int
    active_days: int
    total_words_added: int
    mastered_words: int


class LearningCurvePoint(BaseModel):
    """学习曲线数据点"""

    date: str
    words_learned: int
    words_reviewed: int
    accuracy: float
    study_time: int


class LearningCurveResponse(BaseModel):
    """学习曲线响应"""

    period: str  # week/month/year
    data: list[LearningCurvePoint]


class VocabularyGrowthPoint(BaseModel):
    """词汇增长数据点"""

    date: str
    total_words: int
    new_words: int
    mastered_words: int


class VocabularyGrowthResponse(BaseModel):
    """词汇增长趋势响应"""

    period: str
    data: list[VocabularyGrowthPoint]


class AccuracyDistributionResponse(BaseModel):
    """正确率分布响应"""

    by_mode: dict[str, float]  # 按学习模式分组
    by_time: dict[str, float]  # 按时间段分组
    overall: float


class StudyTimeDistributionResponse(BaseModel):
    """学习时间分布响应"""

    by_hour: dict[int, int]  # 按小时分布
    by_day_of_week: dict[int, int]  # 按星期分布
    peak_hour: int
    peak_day: int


class LeaderboardEntry(BaseModel):
    """排行榜条目"""

    rank: int
    user_id: int
    username: str
    avatar: str | None
    score: int
    words_learned: int
    streak: int


class LeaderboardResponse(BaseModel):
    """排行榜响应"""

    period: str  # daily/weekly/monthly
    type: str  # words/streak/accuracy
    updated_at: datetime
    entries: list[LeaderboardEntry]
    my_rank: int | None = None


class ReportResponse(BaseModel):
    """学习报告响应"""

    report_type: str  # weekly/monthly
    period_start: date
    period_end: date
    summary: dict
    highlights: list[str]
    suggestions: list[str]
    charts: dict


class AnalyticsInsight(BaseModel):
    """分析洞察"""

    type: str  # strength/weakness/suggestion/trend
    title: str
    description: str
    priority: int  # 1-5, 5最高
    data: dict | None = None


class LearningAnalyticsResponse(BaseModel):
    """学习分析响应"""

    overall_score: float  # 综合学习评分 0-100
    insights: list[AnalyticsInsight]
    recommendations: list[str]
    best_study_time: str | None
    struggling_words: list[dict]
    strong_areas: list[str]