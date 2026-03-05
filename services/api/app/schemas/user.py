"""用户相关Schema"""

from datetime import datetime

from pydantic import BaseModel, EmailStr, Field


class UserBase(BaseModel):
    """用户基础Schema"""

    email: EmailStr
    username: str = Field(..., min_length=2, max_length=50)


class UserCreate(UserBase):
    """用户注册Schema"""

    password: str = Field(..., min_length=6, max_length=100)


class UserUpdate(BaseModel):
    """用户更新Schema"""

    username: str | None = Field(None, min_length=2, max_length=50)
    avatar_url: str | None = None
    bio: str | None = None


class UserResponse(UserBase):
    """用户响应Schema"""

    id: int
    avatar_url: str | None = None
    bio: str | None = None
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class UserLogin(BaseModel):
    """用户登录Schema"""

    email: EmailStr
    password: str


class Token(BaseModel):
    """Token响应Schema"""

    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class TokenPayload(BaseModel):
    """Token载荷Schema"""

    sub: int  # user_id
    exp: datetime
    iat: datetime
    type: str  # access or refresh


class PasswordChange(BaseModel):
    """修改密码Schema"""

    old_password: str
    new_password: str = Field(..., min_length=6, max_length=100)