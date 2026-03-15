# 开发环境配置指南

本文档帮助你快速搭建 Abandon 背单词应用的开发环境。

## 目录

- [环境要求](#环境要求)
- [快速开始](#快速开始)
- [后端API配置](#后端api配置)
- [前端Web配置](#前端web配置)
- [移动端配置](#移动端配置)
- [常见问题](#常见问题)

---

## 环境要求

| 工具 | 版本要求 | 说明 |
|------|----------|------|
| Node.js | >= 18.0 | 前端和移动端开发 |
| pnpm | >= 8.0 | Monorepo包管理 |
| Python | >= 3.11 | 后端API开发 |
| PostgreSQL | >= 14 | 数据库 |
| Redis | >= 6.0 | 缓存和Token存储 |

---

## 快速开始

### 1. 克隆项目

```bash
git clone <repository-url>
cd Abandon
```

### 2. 安装依赖

```bash
# 安装前端和移动端依赖
pnpm install

# 安装后端依赖
cd services/api
python -m venv .venv
source .venv/bin/activate  # macOS/Linux
# .venv\Scripts\activate   # Windows
pip install -r requirements.txt
```

### 3. 启动服务

```bash
# 启动数据库（macOS Homebrew）
brew services start postgresql@15
brew services start redis

# 启动后端API
cd services/api
source .venv/bin/activate
uvicorn app.main:app --reload --port 8000

# 启动Web前端（新终端）
cd apps/web
pnpm dev

# 启动移动端（新终端）
cd apps/mobile
pnpm start
```

---

## 后端API配置

### 数据库配置

#### macOS (Homebrew)

```bash
# 安装 PostgreSQL 和 Redis
brew install postgresql@15 redis

# 启动服务
brew services start postgresql@15
brew services start redis

# 创建数据库
/opt/homebrew/opt/postgresql@15/bin/createdb abandon
```

#### 环境变量

在 `services/api/` 目录下创建 `.env` 文件：

```env
# 应用配置
APP_NAME=Abandon API
APP_ENV=development
DEBUG=true
APP_SECRET_KEY=dev-secret-key-change-in-production

# 数据库配置
DATABASE_URL=postgresql+asyncpg://<username>@localhost:5432/abandon

# Redis配置
REDIS_URL=redis://localhost:6379/0

# JWT配置
JWT_SECRET_KEY=dev-jwt-secret-key-change-in-production
JWT_ALGORITHM=HS256
JWT_ACCESS_TOKEN_EXPIRE_MINUTES=30
JWT_REFRESH_TOKEN_EXPIRE_DAYS=7

# CORS配置
CORS_ORIGINS=["http://localhost:3000","http://localhost:8081"]

# OAuth配置（可选）
GOOGLE_CLIENT_ID=
GOOGLE_CLIENT_SECRET=
GOOGLE_REDIRECT_URI=http://localhost:8000/oauth/google/callback

GITHUB_CLIENT_ID=
GITHUB_CLIENT_SECRET=
GITHUB_REDIRECT_URI=http://localhost:8000/oauth/github/callback
```

### 数据库迁移

```bash
cd services/api
source .venv/bin/activate

# 运行迁移
alembic upgrade head

# 创建新迁移（修改模型后）
alembic revision --autogenerate -m "描述"
```

### 导入词库数据

```bash
cd services/api
source .venv/bin/activate

# 导入所有预置词书
python -m scripts.import_words --all

# 导入指定词书
python -m scripts.import_words --book data/cet4.csv --name "四级词汇"
```

### API文档

启动后端服务后访问：
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

---

## 前端Web配置

### 开发服务器

```bash
cd apps/web
pnpm dev
```

访问 http://localhost:3000

### 环境变量

在 `apps/web/` 目录下创建 `.env.local` 文件：

```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

---

## 移动端配置

### 开发服务器

```bash
cd apps/mobile
pnpm start
```

### 运行方式

- **iOS模拟器**: 按 `i` 键
- **Android模拟器**: 按 `a` 键
- **真机调试**: 使用 Expo Go 扫描二维码

### 环境变量

在 `apps/mobile/` 目录下创建 `.env` 文件：

```env
EXPO_PUBLIC_API_URL=http://localhost:8000
```

> 注意：真机调试时需要将 `localhost` 改为电脑的局域网IP地址

---

## API测试指南

### 测试账户

```bash
# 注册新用户
curl -X POST http://localhost:8000/users/register \
  -H "Content-Type: application/json" \
  -d '{"username":"testuser","email":"test@example.com","password":"Test123456"}'

# 登录获取Token
curl -X POST http://localhost:8000/users/login \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"Test123456"}'
```

### 常用API端点

| 端点 | 方法 | 说明 |
|------|------|------|
| `/health` | GET | 健康检查 |
| `/users/register` | POST | 用户注册 |
| `/users/login` | POST | 用户登录 |
| `/users/me` | GET | 获取当前用户 |
| `/words/books` | GET | 获取词书列表 |
| `/words/books/{id}` | GET | 获取词书详情 |
| `/learning/today` | GET | 获取今日学习词汇 |
| `/learning/stats` | GET | 获取学习统计 |
| `/learning/review` | POST | 提交复习结果 |

### 使用Token访问API

```bash
TOKEN="your-access-token"

curl http://localhost:8000/users/me \
  -H "Authorization: Bearer $TOKEN"
```

---

## 常见问题

### Q: 数据库连接失败

检查PostgreSQL服务是否启动：
```bash
# macOS
brew services list

# 启动服务
brew services start postgresql@15
```

### Q: Redis连接失败

检查Redis服务是否启动：
```bash
# macOS
brew services list

# 启动服务
brew services start redis

# 测试连接
redis-cli ping
```

### Q: 安装Python依赖失败

确保使用Python 3.11+：
```bash
python --version

# 创建虚拟环境
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### Q: 前端无法连接后端API

1. 确认后端服务已启动
2. 检查CORS配置是否正确
3. 检查API URL配置

### Q: 移动端真机无法访问API

将API URL改为电脑的局域网IP：
```env
# 查看电脑IP
ifconfig | grep "inet " | grep -v 127.0.0.1

# 修改配置
EXPO_PUBLIC_API_URL=http://192.168.1.xxx:8000
```

### Q: bcrypt版本兼容问题

```bash
pip install "bcrypt>=4.0.0,<5.0.0"
```

---

## 项目结构

```
Abandon/
├── apps/
│   ├── web/                 # Web前端 (Next.js)
│   └── mobile/              # 移动端 (Expo)
├── services/
│   └── api/                 # 后端API (FastAPI)
│       ├── app/
│       │   ├── routers/     # API路由
│       │   ├── models/      # 数据库模型
│       │   ├── schemas/     # Pydantic模型
│       │   ├── services/    # 业务逻辑
│       │   └── middleware/  # 中间件
│       ├── scripts/         # 脚本
│       ├── data/            # 数据文件
│       └── alembic/         # 数据库迁移
├── packages/
│   ├── types/               # 共享类型
│   └── utils/               # 共享工具
└── docs/                    # 文档
```

---

## 联系方式

如有问题，请联系团队成员或在项目Issue中提问。