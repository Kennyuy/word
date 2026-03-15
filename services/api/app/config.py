"""配置管理模块"""

from functools import lru_cache
from typing import Any

from pydantic import field_validator, ValidationError
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """应用配置"""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    # 应用配置
    app_name: str = "Abandon API"
    app_env: str = "development"
    debug: bool = True
    app_secret_key: str = "change-me-in-production"

    # 数据库配置
    database_url: str = "postgresql+asyncpg://postgres:password@localhost:5432/abandon"

    # Redis配置
    redis_url: str = "redis://localhost:6379/0"

    # JWT配置
    jwt_secret_key: str = "change-me-in-production"
    jwt_algorithm: str = "HS256"
    jwt_access_token_expire_minutes: int = 30
    jwt_refresh_token_expire_days: int = 7

    # CORS配置
    cors_origins: list[str] = ["http://localhost:3000", "http://localhost:8081"]

    # OAuth 配置 - Google
    google_client_id: str = ""
    google_client_secret: str = ""
    google_redirect_uri: str = "http://localhost:8000/oauth/google/callback"

    # OAuth 配置 - GitHub
    github_client_id: str = ""
    github_client_secret: str = ""
    github_redirect_uri: str = "http://localhost:8000/oauth/github/callback"

    @field_validator("jwt_secret_key", "app_secret_key", mode="after")
    @classmethod
    def validate_secret_keys(cls, v: str, info) -> str:
        if info.data.get("app_env") == "production" and v == "change-me-in-production":
            raise ValueError("生产环境必须设置强密钥，不能使用默认值")
        if v == "change-me-in-production" and len(v) < 32:
            raise ValueError("密钥长度必须至少32字符")
        return v

    @field_validator("cors_origins", mode="before")
    @classmethod
    def parse_cors_origins(cls, v: Any) -> list[str]:
        if isinstance(v, str):
            import json

            return json.loads(v)
        return v

    @property
    def is_development(self) -> bool:
        return self.app_env == "development"

    @property
    def is_production(self) -> bool:
        return self.app_env == "production"


@lru_cache
def get_settings() -> Settings:
    """获取配置单例"""
    return Settings()