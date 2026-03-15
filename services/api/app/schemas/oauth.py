"""OAuth 相关 Schema"""

from pydantic import BaseModel


class OAuthUserInfo(BaseModel):
    """OAuth 用户信息"""

    provider: str  # google, github
    provider_user_id: str
    email: str
    username: str
    avatar_url: str | None = None


class OAuthAuthorizeResponse(BaseModel):
    """OAuth 授权 URL 响应"""

    authorize_url: str
    state: str


class OAuthCallbackRequest(BaseModel):
    """OAuth 回调请求"""

    code: str
    state: str


class OAuthBindRequest(BaseModel):
    """OAuth 绑定请求（已登录用户绑定第三方账号）"""

    provider: str  # google, github