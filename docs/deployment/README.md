# Abandon 部署文档

本文档详细说明 Abandon 应用的生产环境部署流程。

## 目录

- [系统要求](#系统要求)
- [部署架构](#部署架构)
- [快速部署](#快速部署)
- [详细配置](#详细配置)
- [SSL 证书配置](#ssl-证书配置)
- [数据库备份](#数据库备份)
- [移动端构建](#移动端构建)
- [监控与日志](#监控与日志)
- [故障排除](#故障排除)

---

## 系统要求

### 服务器配置

| 组件 | 最低要求 | 推荐配置 |
|------|----------|----------|
| CPU | 2 核 | 4 核+ |
| 内存 | 4 GB | 8 GB+ |
| 存储 | 50 GB SSD | 100 GB SSD |
| 操作系统 | Ubuntu 22.04 LTS | Ubuntu 24.04 LTS |

### 软件依赖

- Docker 24.0+
- Docker Compose v2+
- Git
- certbot (用于 SSL 证书)

---

## 部署架构

```
                    ┌─────────────────┐
                    │   Load Balancer │
                    │   (Nginx/HTTPS) │
                    └────────┬────────┘
                             │
              ┌──────────────┼──────────────┐
              │              │              │
        ┌─────▼─────┐  ┌─────▼─────┐  ┌─────▼─────┐
        │    Web    │  │    API    │  │  Mobile   │
        │  (React)  │  │ (FastAPI) │  │  (Expo)   │
        └─────┬─────┘  └─────┬─────┘  └───────────┘
              │              │
              │    ┌─────────┴─────────┐
              │    │                   │
        ┌─────▼────▼─────┐   ┌─────────▼─────────┐
        │   PostgreSQL   │   │       Redis       │
        │   (数据库)      │   │     (缓存)        │
        └────────────────┘   └───────────────────┘
```

---

## 快速部署

### 1. 克隆代码

```bash
git clone https://github.com/your-org/abandon.git
cd abandon
```

### 2. 配置环境变量

```bash
# 复制环境变量模板
cp .env.production.example .env.production

# 编辑配置文件
vim .env.production
```

**必须修改的配置项：**

```bash
# 数据库密码
POSTGRES_PASSWORD=<your-secure-password>

# JWT 密钥（生成方法: openssl rand -hex 32）
JWT_SECRET_KEY=<your-jwt-secret>
APP_SECRET_KEY=<your-app-secret>

# CORS 允许的域名
CORS_ORIGINS=["https://your-domain.com"]
```

### 3. 启动服务

```bash
# 构建并启动所有服务
docker-compose up -d --build

# 查看服务状态
docker-compose ps

# 查看日志
docker-compose logs -f
```

### 4. 验证部署

```bash
# 检查 API 健康状态
curl http://localhost:8000/health

# 检查前端
curl http://localhost:80/health
```

---

## 详细配置

### PostgreSQL 配置

生产环境配置文件位于 `infra/docker/postgres/postgresql.conf`。

**启动时挂载配置：**

```yaml
# docker-compose.yml
postgres:
  volumes:
    - ./infra/docker/postgres/postgresql.conf:/etc/postgresql/postgresql.conf:ro
  command: postgres -c config_file=/etc/postgresql/postgresql.conf
```

### Redis 配置

生产环境配置文件位于 `infra/docker/redis/redis.conf`。

**启动时挂载配置：**

```yaml
# docker-compose.yml
redis:
  volumes:
    - ./infra/docker/redis/redis.conf:/usr/local/etc/redis/redis.conf:ro
  command: redis-server /usr/local/etc/redis/redis.conf
```

### API 服务配置

| 环境变量 | 说明 | 默认值 |
|----------|------|--------|
| `APP_ENV` | 运行环境 | production |
| `DATABASE_URL` | 数据库连接 | - |
| `REDIS_URL` | Redis 连接 | - |
| `JWT_SECRET_KEY` | JWT 密钥 | - |
| `API_WORKERS` | Worker 数量 | 4 |

---

## SSL 证书配置

### 使用 Let's Encrypt

1. **安装 certbot：**

```bash
sudo apt-get update
sudo apt-get install certbot python3-certbot-nginx
```

2. **获取证书：**

```bash
# 停止 nginx（如果正在运行）
docker-compose stop web

# 获取证书
sudo certbot certonly --standalone -d abandon.app -d www.abandon.app

# 启动服务
docker-compose up -d
```

3. **配置自动续期：**

```bash
# 添加定时任务
sudo crontab -e

# 添加以下行（每天凌晨 3 点检查续期）
0 3 * * * certbot renew --quiet --post-hook "docker-compose restart web"
```

### Nginx SSL 配置

SSL 配置文件位于 `infra/docker/nginx/ssl.conf`，包含：

- TLS 1.2/1.3 支持
- 现代加密套件
- HSTS 头部
- OCSP Stapling

---

## 数据库备份

### 手动备份

```bash
# 执行备份
./infra/scripts/backup.sh

# 查看备份列表
./infra/scripts/restore.sh -l
```

### 自动备份（定时任务）

```bash
# 编辑 crontab
crontab -e

# 添加每天凌晨 2 点自动备份
0 2 * * * /opt/abandon/infra/scripts/backup.sh >> /var/log/abandon-backup.log 2>&1
```

### 恢复数据库

```bash
# 列出可用备份
./infra/scripts/restore.sh -l

# 恢复指定备份
./infra/scripts/restore.sh -f abandon_20240101_020000.sql.gz
```

---

## 移动端构建

### 配置 EAS

1. **安装 EAS CLI：**

```bash
npm install -g eas-cli
```

2. **登录 Expo 账户：**

```bash
eas login
```

3. **配置项目：**

```bash
cd apps/mobile
eas build:configure
```

### 构建应用

```bash
# Android 预览版（APK）
eas build --platform android --profile preview

# Android 生产版（AAB）
eas build --platform android --profile production

# iOS 生产版
eas build --platform ios --profile production
```

### 提交到应用商店

```bash
# Android
eas submit --platform android --profile production

# iOS
eas submit --platform ios --profile production
```

---

## 监控与日志

### 健康检查端点

| 端点 | 说明 | 用途 |
|------|------|------|
| `/health` | 基本健康检查 | 负载均衡器 |
| `/health/ready` | 就绪检查 | K8s/Docker |
| `/health/live` | 存活检查 | K8s/Docker |
| `/health/details` | 详细系统信息 | 监控面板 |

### 日志查看

```bash
# 查看所有服务日志
docker-compose logs -f

# 查看特定服务日志
docker-compose logs -f api
docker-compose logs -f postgres

# 查看最近 100 行
docker-compose logs --tail=100 api
```

### 推荐监控方案

- **Sentry** - 错误追踪
- **Grafana + Prometheus** - 指标监控
- **UptimeRobot** - 服务可用性监控

---

## 故障排除

### 常见问题

#### 1. 容器无法启动

```bash
# 查看容器状态
docker-compose ps

# 查看错误日志
docker-compose logs api

# 重新构建
docker-compose build --no-cache api
docker-compose up -d api
```

#### 2. 数据库连接失败

```bash
# 检查 PostgreSQL 是否运行
docker-compose ps postgres

# 检查连接
docker-compose exec postgres psql -U abandon -d abandon -c "SELECT 1"

# 检查环境变量
docker-compose exec api env | grep DATABASE
```

#### 3. Redis 连接失败

```bash
# 检查 Redis 是否运行
docker-compose ps redis

# 测试连接
docker-compose exec redis redis-cli ping
```

#### 4. 前端无法访问 API

```bash
# 检查 CORS 配置
docker-compose exec api env | grep CORS

# 检查 Nginx 代理配置
docker-compose exec web cat /etc/nginx/nginx.conf | grep -A 10 "/api"
```

### 重置服务

```bash
# 停止所有服务
docker-compose down

# 删除所有数据（危险操作！）
docker-compose down -v

# 重新启动
docker-compose up -d --build
```

---

## 附录

### 端口说明

| 服务 | 端口 | 说明 |
|------|------|------|
| Web | 80/443 | HTTP/HTTPS |
| API | 8000 | API 服务 |
| PostgreSQL | 5432 | 数据库 |
| Redis | 6379 | 缓存 |

### 文件结构

```
abandon/
├── docker-compose.yml          # Docker 编排文件
├── .env.production.example     # 环境变量模板
├── infra/
│   ├── docker/
│   │   ├── postgres/
│   │   │   └── postgresql.conf # PostgreSQL 配置
│   │   ├── redis/
│   │   │   └── redis.conf      # Redis 配置
│   │   └── nginx/
│   │       └── ssl.conf        # SSL 配置
│   └── scripts/
│       ├── backup.sh           # 备份脚本
│       └── restore.sh          # 恢复脚本
├── services/api/
│   └── Dockerfile              # API Dockerfile
├── apps/web/
│   ├── Dockerfile              # Web Dockerfile
│   ├── nginx.conf              # Nginx 配置
│   └── .env.production         # 前端环境变量
└── apps/mobile/
    ├── eas.json                # EAS 配置
    ├── app.json                # Expo 配置
    └── .env.production         # 移动端环境变量
```

---

## 更新日志

| 日期 | 版本 | 说明 |
|------|------|------|
| 2024-01-01 | 1.0.0 | 初始部署配置 |