"""SQLAlchemy模型模块"""

from app.models.user import User
from app.models.word import (
    UserWordBook,
    Word,
    WordBook,
    WordBookWord,
    WordDefinition,
    WordTag,
    WordTagRelation,
)
from app.models.learning import Achievement, DailyStats, LearningRecord, UserAchievement, UserWord

__all__ = [
    "User",
    "WordBook",
    "Word",
    "WordDefinition",
    "WordTag",
    "WordTagRelation",
    "WordBookWord",
    "UserWordBook",
    "UserWord",
    "LearningRecord",
    "DailyStats",
    "Achievement",
    "UserAchievement",
]