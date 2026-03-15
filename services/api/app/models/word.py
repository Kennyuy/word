"""词库模型"""

from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class WordBook(Base):
    """词书表"""

    __tablename__ = "word_books"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    cover_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    author: Mapped[str | None] = mapped_column(String(100), nullable=True)

    word_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    is_public: Mapped[bool] = mapped_column(default=True, nullable=False)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False
    )

    # 关系
    words = relationship("WordBookWord", back_populates="word_book", cascade="all, delete-orphan")
    user_books = relationship("UserWordBook", back_populates="word_book", cascade="all, delete-orphan")


class Word(Base):
    """词汇表"""

    __tablename__ = "words"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    word: Mapped[str] = mapped_column(String(100), unique=True, index=True, nullable=False)
    phonetic_us: Mapped[str | None] = mapped_column(String(100), nullable=True)
    phonetic_uk: Mapped[str | None] = mapped_column(String(100), nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)

    # 关系
    definitions = relationship("WordDefinition", back_populates="word", cascade="all, delete-orphan")
    user_words = relationship("UserWord", back_populates="word", cascade="all, delete-orphan")
    book_words = relationship("WordBookWord", back_populates="word", cascade="all, delete-orphan")
    favorite_entries = relationship("UserFavoriteWord", back_populates="word", cascade="all, delete-orphan")


class WordDefinition(Base):
    """词汇释义表"""

    __tablename__ = "word_definitions"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    word_id: Mapped[int] = mapped_column(ForeignKey("words.id", ondelete="CASCADE"), nullable=False)
    pos: Mapped[str | None] = mapped_column(String(20), nullable=True)  # part of speech 词性
    definition: Mapped[str] = mapped_column(Text, nullable=False)
    definition_cn: Mapped[str | None] = mapped_column(Text, nullable=True)
    example: Mapped[str | None] = mapped_column(Text, nullable=True)
    example_cn: Mapped[str | None] = mapped_column(Text, nullable=True)

    # 关系
    word = relationship("Word", back_populates="definitions")


class WordTag(Base):
    """词汇标签表"""

    __tablename__ = "word_tags"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)

    # 关系
    word_tags = relationship("WordTagRelation", back_populates="tag", cascade="all, delete-orphan")


class WordTagRelation(Base):
    """词汇-标签关联表"""

    __tablename__ = "word_tag_relations"

    word_id: Mapped[int] = mapped_column(ForeignKey("words.id", ondelete="CASCADE"), primary_key=True)
    tag_id: Mapped[int] = mapped_column(ForeignKey("word_tags.id", ondelete="CASCADE"), primary_key=True)

    # 关系
    word = relationship("Word")
    tag = relationship("WordTag", back_populates="word_tags")


class WordBookWord(Base):
    """词书-词汇关联表"""

    __tablename__ = "word_book_words"

    book_id: Mapped[int] = mapped_column(ForeignKey("word_books.id", ondelete="CASCADE"), primary_key=True)
    word_id: Mapped[int] = mapped_column(ForeignKey("words.id", ondelete="CASCADE"), primary_key=True)
    order: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    # 关系
    word_book = relationship("WordBook", back_populates="words")
    word = relationship("Word", back_populates="book_words")


class UserWordBook(Base):
    """用户词书关联表"""

    __tablename__ = "user_word_books"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    book_id: Mapped[int] = mapped_column(ForeignKey("word_books.id", ondelete="CASCADE"), nullable=False)

    progress: Mapped[int] = mapped_column(Integer, default=0, nullable=False)  # 学习进度
    daily_goal: Mapped[int] = mapped_column(Integer, default=20, nullable=False)  # 每日目标

    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False
    )

    # 关系
    user = relationship("User", back_populates="word_books")
    word_book = relationship("WordBook", back_populates="user_books")


class UserFavoriteWord(Base):
    """用户生词本/收藏词汇表"""

    __tablename__ = "user_favorite_words"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    word_id: Mapped[int] = mapped_column(ForeignKey("words.id", ondelete="CASCADE"), nullable=False)

    note: Mapped[str | None] = mapped_column(Text, nullable=True)  # 用户笔记

    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)

    # 关系
    user = relationship("User", back_populates="favorite_words")
    word = relationship("Word", back_populates="favorite_entries")