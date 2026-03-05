"""学习记录模型"""

from datetime import datetime, date

from sqlalchemy import Date, DateTime, ForeignKey, Integer, SmallInteger
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class UserWord(Base):
    """用户词汇学习状态表"""

    __tablename__ = "user_words"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    word_id: Mapped[int] = mapped_column(ForeignKey("words.id", ondelete="CASCADE"), nullable=False)

    # SM-2算法参数
    easiness_factor: Mapped[float] = mapped_column(default=2.5, nullable=False)  # 难度因子
    interval: Mapped[int] = mapped_column(Integer, default=0, nullable=False)  # 复习间隔(天)
    repetitions: Mapped[int] = mapped_column(Integer, default=0, nullable=False)  # 连续正确次数

    # 学习状态
    status: Mapped[int] = mapped_column(SmallInteger, default=0, nullable=False)  # 0:新词 1:学习中 2:已掌握
    mastery_level: Mapped[float] = mapped_column(default=0.0, nullable=False)  # 掌握度 0-1

    # 时间记录
    first_learned_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    next_review_at: Mapped[date | None] = mapped_column(Date, nullable=True)
    last_review_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False
    )

    # 关系
    user = relationship("User")
    word = relationship("Word", back_populates="user_words")


class LearningRecord(Base):
    """学习记录表"""

    __tablename__ = "learning_records"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    word_id: Mapped[int] = mapped_column(ForeignKey("words.id", ondelete="CASCADE"), nullable=False)

    # 学习结果
    is_correct: Mapped[bool] = mapped_column(nullable=False)
    response_time: Mapped[int] = mapped_column(Integer, default=0, nullable=False)  # 响应时间(毫秒)
    quality: Mapped[int] = mapped_column(SmallInteger, nullable=False)  # SM-2质量评分 0-5

    # 学习模式
    mode: Mapped[str] = mapped_column(default="card", nullable=False)  # card/choice/spell/listen

    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)

    # 关系
    user = relationship("User", back_populates="learning_records")
    word = relationship("Word")


class DailyStats(Base):
    """每日学习统计表"""

    __tablename__ = "daily_stats"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    date: Mapped[date] = mapped_column(Date, nullable=False)

    # 学习数据
    words_learned: Mapped[int] = mapped_column(Integer, default=0, nullable=False)  # 新学单词数
    words_reviewed: Mapped[int] = mapped_column(Integer, default=0, nullable=False)  # 复习单词数
    words_correct: Mapped[int] = mapped_column(Integer, default=0, nullable=False)  # 正确数
    words_wrong: Mapped[int] = mapped_column(Integer, default=0, nullable=False)  # 错误数

    # 时间数据
    study_time: Mapped[int] = mapped_column(Integer, default=0, nullable=False)  # 学习时长(秒)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False
    )

    # 关系
    user = relationship("User")


class Achievement(Base):
    """成就表"""

    __tablename__ = "achievements"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    code: Mapped[str] = mapped_column(unique=True, nullable=False)  # 成就代码
    name: Mapped[str] = mapped_column(nullable=False)
    description: Mapped[str] = mapped_column(nullable=False)
    icon: Mapped[str | None] = mapped_column(nullable=True)

    # 解锁条件
    condition_type: Mapped[str] = mapped_column(nullable=False)  # words_learned/days_streak/accuracy
    condition_value: Mapped[int] = mapped_column(Integer, nullable=False)

    # 奖励
    points: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)


class UserAchievement(Base):
    """用户成就关联表"""

    __tablename__ = "user_achievements"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    achievement_id: Mapped[int] = mapped_column(ForeignKey("achievements.id", ondelete="CASCADE"), nullable=False)

    unlocked_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)

    # 关系
    user = relationship("User", back_populates="achievements")
    achievement = relationship("Achievement")