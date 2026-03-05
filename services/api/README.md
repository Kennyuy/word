# Abandon API

智能背单词应用后端服务

## 技术栈

- **框架**: FastAPI
- **数据库**: PostgreSQL + SQLAlchemy (异步)
- **缓存**: Redis
- **认证**: JWT

## 快速开始

### 环境要求

- Python 3.11+
- PostgreSQL 15+
- Redis 7+

### 安装依赖

```bash
pip install -e .
# 或开发环境
pip install -e ".[dev]"
```

### 配置环境变量

```bash
cp .env.example .env
# 编辑 .env 配置数据库和Redis连接信息
```

### 启动服务

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### API文档

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## 项目结构

```
services/api/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI入口
│   ├── config.py            # 配置管理
│   ├── database.py          # 数据库连接
│   ├── cache.py             # Redis连接
│   ├── logging_config.py    # 日志配置
│   ├── routers/             # API路由
│   ├── models/              # SQLAlchemy模型
│   ├── schemas/             # Pydantic模型
│   ├── services/            # 业务逻辑
│   └── utils/               # 工具函数
├── tests/                   # 测试文件
├── pyproject.toml           # 项目配置
└── .env.example             # 环境变量示例
```

## 开发规范

- 代码格式化: Black
- 代码检查: Ruff
- 类型检查: MyPy
- 提交规范: Conventional Commits