"""安全中间件模块"""

import time
import uuid
from collections import defaultdict
from datetime import datetime
from typing import Callable

from fastapi import Request, Response
from fastapi.responses import JSONResponse
from redis.asyncio import Redis
from starlette.middleware.base import BaseHTTPMiddleware

from app.cache import get_redis
from app.config import get_settings

settings = get_settings()


class RequestIDMiddleware(BaseHTTPMiddleware):
    """请求追踪ID中间件"""

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        # 获取或生成请求ID
        request_id = request.headers.get("X-Request-ID") or str(uuid.uuid4())

        # 将请求ID添加到请求状态
        request.state.request_id = request_id

        # 处理请求
        response = await call_next(request)

        # 在响应头中添加请求ID
        response.headers["X-Request-ID"] = request_id

        return response


class MaxBodySizeMiddleware(BaseHTTPMiddleware):
    """请求体大小限制中间件"""

    def __init__(self, app, max_size: int = 1024 * 1024):  # 默认1MB
        super().__init__(app)
        self.max_size = max_size

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        if request.method in ["POST", "PUT", "PATCH"]:
            content_length = request.headers.get("content-length")
            if content_length and int(content_length) > self.max_size:
                return JSONResponse(
                    status_code=413,
                    content={"detail": "请求体过大"},
                )
        return await call_next(request)


class RateLimitMiddleware(BaseHTTPMiddleware):
    """速率限制中间件

    使用 Redis 实现滑动窗口速率限制
    """

    def __init__(self, app, requests_per_minute: int = 60):
        super().__init__(app)
        self.requests_per_minute = requests_per_minute
        self.window_seconds = 60

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        # 排除健康检查等路径
        if request.url.path in ["/health", "/health/ready", "/health/live", "/docs", "/redoc", "/openapi.json"]:
            return await call_next(request)

        # 获取客户端 IP
        client_ip = self._get_client_ip(request)

        # 获取 Redis 客户端
        redis: Redis = await get_redis()

        # 滑动窗口速率限制
        key = f"rate_limit:{client_ip}"
        current_time = time.time()
        window_start = current_time - self.window_seconds

        try:
            # 移除过期的请求记录
            await redis.zremrangebyscore(key, 0, window_start)

            # 获取当前窗口内的请求数
            request_count = await redis.zcard(key)

            if request_count >= self.requests_per_minute:
                return JSONResponse(
                    status_code=429,
                    content={
                        "detail": "请求过于频繁，请稍后再试",
                        "retry_after": self.window_seconds,
                    },
                    headers={"Retry-After": str(self.window_seconds)},
                )

            # 记录本次请求
            await redis.zadd(key, {str(current_time): current_time})
            await redis.expire(key, self.window_seconds)

        except Exception:
            # Redis 连接失败时放行请求
            pass

        return await call_next(request)

    def _get_client_ip(self, request: Request) -> str:
        """获取客户端真实 IP"""
        # 检查代理头
        forwarded = request.headers.get("X-Forwarded-For")
        if forwarded:
            return forwarded.split(",")[0].strip()

        real_ip = request.headers.get("X-Real-IP")
        if real_ip:
            return real_ip

        # 直接连接
        if request.client:
            return request.client.host

        return "unknown"


class AuthRateLimitMiddleware(BaseHTTPMiddleware):
    """认证端点速率限制中间件

    为登录、注册等认证端点提供更严格的速率限制
    """

    def __init__(self, app, requests_per_minute: int = 5):
        super().__init__(app)
        self.requests_per_minute = requests_per_minute
        self.window_seconds = 60
        self.auth_paths = ["/users/login", "/users/register", "/users/refresh"]

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        # 仅限制认证端点
        if not any(request.url.path.startswith(path) for path in self.auth_paths):
            return await call_next(request)

        client_ip = self._get_client_ip(request)
        redis: Redis = await get_redis()

        key = f"auth_rate_limit:{client_ip}"
        current_time = time.time()
        window_start = current_time - self.window_seconds

        try:
            await redis.zremrangebyscore(key, 0, window_start)
            request_count = await redis.zcard(key)

            if request_count >= self.requests_per_minute:
                return JSONResponse(
                    status_code=429,
                    content={"detail": "认证请求过于频繁，请稍后再试"},
                    headers={"Retry-After": str(self.window_seconds)},
                )

            await redis.zadd(key, {str(current_time): current_time})
            await redis.expire(key, self.window_seconds)
        except Exception:
            pass

        return await call_next(request)

    def _get_client_ip(self, request: Request) -> str:
        """获取客户端真实 IP"""
        forwarded = request.headers.get("X-Forwarded-For")
        if forwarded:
            return forwarded.split(",")[0].strip()

        real_ip = request.headers.get("X-Real-IP")
        if real_ip:
            return real_ip

        if request.client:
            return request.client.host

        return "unknown"
    """IP 白名单中间件

    仅在生产环境生效，限制只有白名单 IP 可以访问管理接口
    """

    def __init__(self, app, whitelist: list[str] | None = None, protected_paths: list[str] | None = None):
        super().__init__(app)
        self.whitelist = whitelist or []
        self.protected_paths = protected_paths or ["/admin", "/metrics"]

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        # 非生产环境跳过检查
        if not settings.is_production:
            return await call_next(request)

        # 检查是否是受保护的路径
        is_protected = any(request.url.path.startswith(path) for path in self.protected_paths)

        if not is_protected:
            return await call_next(request)

        # 获取客户端 IP
        client_ip = self._get_client_ip(request)

        # 检查白名单
        if self.whitelist and client_ip not in self.whitelist:
            return JSONResponse(
                status_code=403,
                content={"detail": "访问被拒绝"},
            )

        return await call_next(request)

    def _get_client_ip(self, request: Request) -> str:
        """获取客户端真实 IP"""
        forwarded = request.headers.get("X-Forwarded-For")
        if forwarded:
            return forwarded.split(",")[0].strip()

        real_ip = request.headers.get("X-Real-IP")
        if real_ip:
            return real_ip

        if request.client:
            return request.client.host

        return "unknown"


class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    """安全头中间件

    添加常用的安全相关 HTTP 头
    """

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        response = await call_next(request)

        # 防止点击劫持
        response.headers["X-Frame-Options"] = "DENY"

        # 防止 MIME 类型嗅探
        response.headers["X-Content-Type-Options"] = "nosniff"

        # XSS 保护
        response.headers["X-XSS-Protection"] = "1; mode=block"

        # 引用策略
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"

        # 内容安全策略（API 服务使用简化版本）
        response.headers["Content-Security-Policy"] = "default-src 'self'"

        # 权限策略
        response.headers["Permissions-Policy"] = "geolocation=(), microphone=(), camera=()"

        return response


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    """请求日志中间件

    记录所有请求的基本信息
    """

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        start_time = time.time()

        # 处理请求
        response = await call_next(request)

        # 计算处理时间
        process_time = time.time() - start_time

        # 脱敏查询参数
        query_params = dict(request.query_params)
        sensitive_keys = ["password", "token", "secret", "key", "authorization"]
        for key in sensitive_keys:
            if key in query_params:
                query_params[key] = "***"

        # 记录日志
        log_data = {
            "timestamp": datetime.utcnow().isoformat(),
            "method": request.method,
            "path": request.url.path,
            "query": str(query_params),
            "status_code": response.status_code,
            "process_time_ms": round(process_time * 1000, 2),
            "client_ip": self._get_client_ip(request),
            "user_agent": request.headers.get("User-Agent", "-"),
        }

        # 使用结构化日志
        import logging

        logger = logging.getLogger("abandon.access")

        if response.status_code >= 500:
            logger.error(f"Request failed: {log_data}")
        elif response.status_code >= 400:
            logger.warning(f"Request error: {log_data}")
        else:
            logger.info(f"Request: {log_data}")

        # 添加处理时间到响应头
        response.headers["X-Process-Time"] = f"{process_time:.3f}s"

        return response

    def _get_client_ip(self, request: Request) -> str:
        """获取客户端真实 IP"""
        forwarded = request.headers.get("X-Forwarded-For")
        if forwarded:
            return forwarded.split(",")[0].strip()

        real_ip = request.headers.get("X-Real-IP")
        if real_ip:
            return real_ip

        if request.client:
            return request.client.host

        return "unknown"


class AuditLogMiddleware(BaseHTTPMiddleware):
    """审计日志中间件

    记录敏感操作的详细审计日志
    """

    # 需要审计的路径模式
    AUDIT_PATHS = [
        "/users/login",
        "/users/logout",
        "/users/register",
        "/users/me/password",
        "/oauth/",
    ]

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        # 检查是否需要审计
        should_audit = any(request.url.path.startswith(path) for path in self.AUDIT_PATHS)

        if not should_audit:
            return await call_next(request)

        # 记录请求前的状态
        audit_data = {
            "timestamp": datetime.utcnow().isoformat(),
            "event": "api_request",
            "method": request.method,
            "path": request.url.path,
            "client_ip": self._get_client_ip(request),
            "user_agent": request.headers.get("User-Agent", "-"),
        }

        # 处理请求
        response = await call_next(request)

        # 添加响应状态
        audit_data["status_code"] = response.status_code
        audit_data["event"] = "api_response" if response.status_code < 400 else "api_error"

        # 写入审计日志
        import logging

        audit_logger = logging.getLogger("abandon.audit")
        audit_logger.info(f"AUDIT: {audit_data}")

        return response

    def _get_client_ip(self, request: Request) -> str:
        """获取客户端真实 IP"""
        forwarded = request.headers.get("X-Forwarded-For")
        if forwarded:
            return forwarded.split(",")[0].strip()

        real_ip = request.headers.get("X-Real-IP")
        if real_ip:
            return real_ip

        if request.client:
            return request.client.host

        return "unknown"