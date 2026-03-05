"""日志配置模块"""

import logging
import sys
from typing import Any

from app.config import get_settings

settings = get_settings()


def setup_logging() -> None:
    """配置应用日志"""
    log_level = logging.DEBUG if settings.debug else logging.INFO

    # 日志格式
    log_format = (
        "<green>{time:YYYY-MM-DD HH:mm:ss}</green> | "
        "<level>{level: <8}</level> | "
        "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> | "
        "<level>{message}</level>"
    )

    # 尝试使用loguru（如果可用）
    try:
        from loguru import logger

        # 移除默认处理器
        logger.remove()

        # 添加控制台处理器
        logger.add(
            sys.stdout,
            format=log_format,
            level=log_level,
            colorize=True,
            enqueue=True,
        )

        # 生产环境添加文件日志
        if settings.is_production:
            logger.add(
                "logs/app_{time:YYYY-MM-DD}.log",
                format=log_format,
                level=log_level,
                rotation="00:00",
                retention="30 days",
                compression="zip",
                enqueue=True,
            )

        # 设置为全局日志
        logging.basicConfig(handlers=[LoguruHandler(logger)], level=log_level)

    except ImportError:
        # 回退到标准logging
        logging.basicConfig(
            level=log_level,
            format="%(asctime)s | %(levelname)-8s | %(name)s:%(funcName)s:%(lineno)d | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )


class LoguruHandler(logging.Handler):
    """Loguru与标准logging的桥接处理器"""

    def __init__(self, logger: Any) -> None:
        super().__init__()
        self.logger = logger

    def emit(self, record: logging.LogRecord) -> None:
        try:
            level = self.logger.level(record.levelname).name
        except ValueError:
            level = record.levelno

        frame, depth = logging.currentframe(), 2
        while frame and frame.f_code.co_filename == logging.__file__:
            frame = frame.f_back
            depth += 1

        self.logger.opt(depth=depth, exception=record.exc_info).log(level, record.getMessage())