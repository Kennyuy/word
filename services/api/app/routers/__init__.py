"""API路由模块"""

from app.routers import health, learning, users, words

__all__ = ["health", "users", "words", "learning"]