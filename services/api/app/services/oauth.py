"""OAuth 认证服务模块"""

import secrets
from typing import Any

import httpx

from app.config import get_settings
from app.schemas.oauth import OAuthUserInfo

settings = get_settings()


class OAuthProvider:
    """OAuth 提供商基类"""

    @staticmethod
    def generate_state() -> str:
        """生成随机 state 参数防止 CSRF"""
        return secrets.token_urlsafe(32)


class GoogleOAuth(OAuthProvider):
    """Google OAuth 认证"""

    AUTHORIZE_URL = "https://accounts.google.com/o/oauth2/v2/auth"
    TOKEN_URL = "https://oauth2.googleapis.com/token"
    USER_INFO_URL = "https://www.googleapis.com/oauth2/v2/userinfo"

    @classmethod
    def get_authorize_url(cls, state: str) -> str:
        """获取授权 URL"""
        params = {
            "client_id": settings.google_client_id,
            "redirect_uri": settings.google_redirect_uri,
            "response_type": "code",
            "scope": "openid email profile",
            "state": state,
            "access_type": "offline",
        }
        query = "&".join(f"{k}={v}" for k, v in params.items())
        return f"{cls.AUTHORIZE_URL}?{query}"

    @classmethod
    async def exchange_code(cls, code: str) -> dict[str, Any]:
        """用授权码换取 access token"""
        async with httpx.AsyncClient() as client:
            response = await client.post(
                cls.TOKEN_URL,
                data={
                    "client_id": settings.google_client_id,
                    "client_secret": settings.google_client_secret,
                    "code": code,
                    "redirect_uri": settings.google_redirect_uri,
                    "grant_type": "authorization_code",
                },
                headers={"Accept": "application/json"},
            )
            response.raise_for_status()
            return response.json()

    @classmethod
    async def get_user_info(cls, access_token: str) -> OAuthUserInfo:
        """获取用户信息"""
        async with httpx.AsyncClient() as client:
            response = await client.get(
                cls.USER_INFO_URL,
                headers={"Authorization": f"Bearer {access_token}"},
            )
            response.raise_for_status()
            data = response.json()

        return OAuthUserInfo(
            provider="google",
            provider_user_id=data["id"],
            email=data.get("email", ""),
            username=data.get("name", data.get("email", "").split("@")[0]),
            avatar_url=data.get("picture"),
        )


class GitHubOAuth(OAuthProvider):
    """GitHub OAuth 认证"""

    AUTHORIZE_URL = "https://github.com/login/oauth/authorize"
    TOKEN_URL = "https://github.com/login/oauth/access_token"
    USER_INFO_URL = "https://api.github.com/user"

    @classmethod
    def get_authorize_url(cls, state: str) -> str:
        """获取授权 URL"""
        params = {
            "client_id": settings.github_client_id,
            "redirect_uri": settings.github_redirect_uri,
            "scope": "read:user user:email",
            "state": state,
        }
        query = "&".join(f"{k}={v}" for k, v in params.items())
        return f"{cls.AUTHORIZE_URL}?{query}"

    @classmethod
    async def exchange_code(cls, code: str) -> dict[str, Any]:
        """用授权码换取 access token"""
        async with httpx.AsyncClient() as client:
            response = await client.post(
                cls.TOKEN_URL,
                data={
                    "client_id": settings.github_client_id,
                    "client_secret": settings.github_client_secret,
                    "code": code,
                    "redirect_uri": settings.github_redirect_uri,
                },
                headers={"Accept": "application/json"},
            )
            response.raise_for_status()
            return response.json()

    @classmethod
    async def get_user_info(cls, access_token: str) -> OAuthUserInfo:
        """获取用户信息"""
        async with httpx.AsyncClient() as client:
            # 获取用户基本信息
            response = await client.get(
                cls.USER_INFO_URL,
                headers={
                    "Authorization": f"Bearer {access_token}",
                    "Accept": "application/vnd.github.v3+json",
                },
            )
            response.raise_for_status()
            data = response.json()

            # 如果没有公开邮箱，获取私有邮箱
            email = data.get("email")
            if not email:
                emails_response = await client.get(
                    "https://api.github.com/user/emails",
                    headers={
                        "Authorization": f"Bearer {access_token}",
                        "Accept": "application/vnd.github.v3+json",
                    },
                )
                if emails_response.status_code == 200:
                    emails = emails_response.json()
                    for e in emails:
                        if e.get("primary") and e.get("verified"):
                            email = e["email"]
                            break

        return OAuthUserInfo(
            provider="github",
            provider_user_id=str(data["id"]),
            email=email or f"{data['id']}@github.placeholder",
            username=data.get("login", f"github_{data['id']}"),
            avatar_url=data.get("avatar_url"),
        )


def get_oauth_provider(provider: str) -> type[GoogleOAuth] | type[GitHubOAuth] | None:
    """获取 OAuth 提供商"""
    providers = {
        "google": GoogleOAuth,
        "github": GitHubOAuth,
    }
    return providers.get(provider)