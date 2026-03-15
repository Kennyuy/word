# 部署文档

本文档描述 Abandon 应用的部署流程和配置。

## 目录

- [环境要求](#环境要求)
- [本地开发](#本地开发)
- [生产部署](#生产部署)
- [CI/CD 流程](#cicd-流程)
- [移动端打包](#移动端打包)

---

## 环境要求

### 服务器要求

- Docker 20.10+
- Docker Compose 2.0+
- 至少 2GB 内存
- 至少 10GB 磁盘空间

### 开发环境

- Node.js 20+
- pnpm 8+
- Python 3.11+
- PostgreSQL 15+
- Redis 7+

---

## 本地开发

### 1. 克隆项目

```bash
git clone https://github.com/your-org/abandon.git
cd abandon
```

### 2. 安装依赖

```bash
# 安装 pnpm
npm install -g pnpm

# 安装项目依赖
pnpm install
```

### 3. 配置环境变量

```bash
# 复制环境变量模板
cp .env.example .env

# 编辑 .env 文件，填入实际配置
```

### 4. 启动开发服务

**方式一：使用 Docker Compose（推荐）**

```bash
# 启动所有服务
docker-compose -f docker-compose.yml -f docker-compose.dev.yml up -d

# 查看日志
docker-compose logs -f
```

**方式二：手动启动**

```bash
# 启动 PostgreSQL 和 Redis
docker-compose up postgres redis -d

# 启动后端 API
cd services/api
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload

# 启动前端（另一个终端）
pnpm --filter web dev
```

### 5. 访问应用

- Web 前端: http://localhost:5173
- API 文档: http://localhost:8000/docs
- 健康检查: http://localhost:8000/health

---

## 生产部署

### 1. 服务器准备

```bash
# 安装 Docker
curl -fsSL https://get.docker.com | sh

# 安装 Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose
```

### 2. 部署应用

```bash
# 克隆代码
git clone https://github.com/your-org/abandon.git /opt/abandon
cd /opt/abandon

# 配置环境变量
cp .env.example .env
nano .env  # 编辑配置

# 构建并启动
docker-compose up -d --build
```

### 3. 初始化数据库

```bash
# 运行数据库迁移
docker-compose exec api alembic upgrade head

# 导入初始数据
docker-compose exec api python scripts/import_words.py
```

### 4. 配置 SSL（可选）

推荐使用 Caddy 或 Nginx Proxy Manager 自动配置 HTTPS。

**使用 Caddy：**

```bash
# 添加 Caddy 到 docker-compose.yml
caddy:
  image: caddy:2
  ports:
    - "80:80"
    - "443:443"
  volumes:
    - ./Caddyfile:/etc/caddy/Caddyfile
    - caddy_data:/data
  depends_on:
    - web
    - api
```

**Caddyfile 示例：**

```
abandon.app {
    reverse_proxy web:80
}

api.abandon.app {
    reverse_proxy api:8000
}
```

---

## CI/CD 流程

项目使用 GitHub Actions 实现 CI/CD。

### 工作流程

1. **代码提交** → 触发 CI 流水线
2. **CI 通过** → 自动构建 Docker 镜像（main 分支）
3. **镜像推送** → 自动部署到生产服务器

### 配置 GitHub Secrets

在 GitHub 仓库设置中添加以下 Secrets：

| Secret 名称 | 说明 |
|------------|------|
| `DOCKER_USERNAME` | Docker Hub 用户名 |
| `DOCKER_PASSWORD` | Docker Hub 密码 |
| `DEPLOY_HOST` | 部署服务器地址 |
| `DEPLOY_USER` | SSH 用户名 |
| `DEPLOY_KEY` | SSH 私钥 |

### 手动部署

在 GitHub Actions 页面可以手动触发部署：
1. 选择 "Deploy" 工作流
2. 选择目标环境（staging/production）
3. 点击 "Run workflow"

---

## 移动端打包

### 环境准备

1. 安装 EAS CLI：
```bash
npm install -g eas-cli
```

2. 登录 Expo 账户：
```bash
eas login
```

### 构建应用

**开发版本：**
```bash
cd apps/mobile
eas build --profile development --platform android
```

**预览版本：**
```bash
eas build --profile preview --platform android
```

**生产版本：**
```bash
# Android
eas build --profile production --platform android

# iOS
eas build --profile production --platform ios
```

### 提交到应用商店

```bash
# Android (Google Play)
eas submit --platform android

# iOS (App Store)
eas submit --platform ios
```

---

## 监控与日志

### 查看日志

```bash
# 查看所有服务日志
docker-compose logs -f

# 查看特定服务日志
docker-compose logs -f api
docker-compose logs -f web
```

### 健康检查

```bash
# API 健康检查
curl http://localhost:8000/health

# Web 健康检查
curl http://localhost/health
```

### 数据库备份

```bash
# 备份
docker-compose exec postgres pg_dump -U abandon abandon > backup_$(date +%Y%m%d).sql

# 恢复
docker-compose exec -T postgres psql -U abandon abandon < backup.sql
```

---

## 故障排查

### 常见问题

**1. 数据库连接失败**
- 检查 PostgreSQL 是否启动
- 确认 DATABASE_URL 配置正确
- 检查网络连通性

**2. Redis 连接失败**
- 检查 Redis 是否启动
- 确认 REDIS_URL 配置正确

**3. 前端无法访问 API**
- 检查 CORS 配置
- 确认 API 服务正常运行
- 检查网络/防火墙设置

---

## 更新日志

| 日期 | 版本 | 变更内容 |
|------|------|----------|
| 2026-03-05 | 1.0.0 | 初始部署配置完成 |