# Abandon - 智能背单词应用

## 项目概述

一款基于AI的智能背单词应用，支持iOS/Android/Web三端，采用SM-2算法实现科学复习。

## 技术栈

| 层级 | 技术选型 | 说明 |
|------|----------|------|
| 前端 - Mobile | React Native + Expo | 一套代码生成iOS/Android |
| 前端 - Web | React + React Native Web | 与APP共享80%代码 |
| 后端 | Python + FastAPI | 高性能异步API框架 |
| 数据库 | PostgreSQL + Redis | 结构化数据 + 缓存 |
| 认证 | JWT + OAuth2.0 | 支持第三方登录 |
| 部署 | Docker + 云服务 | 容器化部署 |

## 核心功能模块

1. **词库管理** - 预置词书、自定义词库、标签系统
2. **智能复习** - SM-2算法、艾宾浩斯曲线、个性化调节
3. **学习模式** - 卡片、选择题、拼写、听力
4. **数据统计** - 日历打卡、掌握度分析、成就系统
5. **同步系统** - 增量同步、离线优先、冲突解决

## 项目结构

```
Abandon/
├── apps/
│   ├── mobile/          # React Native + Expo (iOS/Android)
│   └── web/             # React Web应用
├── packages/
│   ├── shared/          # 共享业务逻辑
│   ├── ui/              # 共享UI组件库
│   ├── types/           # TypeScript类型定义
│   └── utils/           # 工具函数库
├── services/
│   ├── api/             # FastAPI后端服务
│   └── ai/              # AI算法服务（SM-2等）
├── infra/
│   ├── docker/          # Docker配置
│   └── scripts/         # 部署脚本
├── docs/                # 项目文档
└── README.md
```

## 快速开始

### 环境要求

- Node.js >= 18.0.0
- pnpm >= 8.0.0
- Python >= 3.11 (后端开发)
- PostgreSQL >= 15
- Redis >= 7

### 安装依赖

```bash
# 安装前端依赖
pnpm install

# 安装后端依赖 (进入services/api目录)
cd services/api
pip install -r requirements.txt
```

### 开发命令

```bash
# 根目录
pnpm lint          # 代码检查
pnpm lint:fix      # 自动修复代码问题
pnpm format        # 格式化代码
pnpm typecheck     # 类型检查

# Web端开发
pnpm --filter web dev

# Mobile端开发
pnpm --filter mobile start

# 后端开发
cd services/api
uvicorn app.main:app --reload
```

## 开发规范

### 代码规范

- **前端**: TypeScript + ESLint + Prettier
- **后端**: Python + Black + Ruff
- **提交信息**: Conventional Commits

### 提交信息格式

```
<type>(<scope>): <subject>

# type 类型:
# feat     - 新功能
# fix      - 修复bug
# docs     - 文档更新
# style    - 代码格式
# refactor - 重构
# perf     - 性能优化
# test     - 测试
# chore    - 构建/工具变动
```

### 分支策略

```
main        - 生产环境
develop     - 开发环境
feature/*   - 功能分支
hotfix/*    - 紧急修复
```

## 共享包使用

```typescript
// 使用共享类型
import { User, Word, LearningRecord } from '@abandon/types';

// 使用工具函数
import { formatDate, isValidEmail } from '@abandon/utils';
```

## 开发阶段

- **Phase 1**: 项目初始化 + 核心架构搭建 (当前)
- **Phase 2**: 后端API + 数据库设计
- **Phase 3**: 前端核心功能开发
- **Phase 4**: 智能复习算法实现
- **Phase 5**: 数据统计与激励系统
- **Phase 6**: 测试与优化
- **Phase 7**: 部署上线

## 阿里云部署指南

### 前置条件

- 阿里云账户
- ECS实例 (推荐配置: 2核4GB内存, Ubuntu 22.04 LTS)
- RDS PostgreSQL 15+ 实例
- Redis 7+ 实例 (可选，使用阿里云ElastiCache)
- 域名 + SSL证书

### ECS 环境配置

```bash
# 更新系统
sudo apt update && sudo apt upgrade -y

# 安装Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# 安装Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose

# 启动Docker
sudo systemctl start docker
sudo systemctl enable docker
```

### 部署步骤

1. **克隆项目**
```bash
git clone <your-repo-url>
cd Abandon
```

2. **配置环境变量**
```bash
# 复制生产环境配置
cp .env.production.example .env.production

# 编辑配置文件，填入阿里云RDS和Redis信息
nano .env.production
```

3. **启动服务**
```bash
# 使用生产环境配置
docker-compose -f docker-compose.yml up -d
```

4. **配置Nginx反向代理**
```bash
# 安装Nginx
sudo apt install nginx -y

# 配置SSL和反向代理
sudo nano /etc/nginx/sites-available/abandon
```

### 必需的环境变量

```env
# 数据库 (阿里云RDS)
DATABASE_URL=postgresql+asyncpg://user:password@rds-endpoint:5432/abandon

# Redis (阿里云ElastiCache或自建)
REDIS_URL=redis://:password@redis-endpoint:6379/0

# JWT密钥 (生成强密钥)
JWT_SECRET_KEY=your-strong-secret-key-min-32-chars
APP_SECRET_KEY=your-strong-app-secret-key-min-32-chars

# 数据库凭证
POSTGRES_USER=your-db-user
POSTGRES_PASSWORD=your-strong-db-password

# 应用环境
APP_ENV=production
DEBUG=false

# CORS配置
CORS_ORIGINS=https://yourdomain.com,https://www.yourdomain.com
```

### 监控和日志

```bash
# 查看容器日志
docker-compose logs -f api

# 查看容器状态
docker-compose ps

# 进入容器调试
docker-compose exec api bash
```

### 常见问题

**Q: 如何更新应用?**
```bash
git pull origin main
docker-compose down
docker-compose up -d
```

**Q: 如何备份数据库?**
- 使用阿里云RDS自动备份功能
- 或手动导出: `pg_dump -h host -U user -d abandon > backup.sql`

**Q: 如何配置SSL证书?**
- 使用阿里云SSL证书服务
- 或使用Let's Encrypt + Certbot

---

详细规划见 `docs/` 目录下各文档。