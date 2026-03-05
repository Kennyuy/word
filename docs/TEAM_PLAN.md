# AI团队规划

## 团队配置

| 成员 | 专业 | 主要职责 | 兼职职责 |
|------|------|----------|----------|
| **成员1** | 前端 | Web端开发、共享UI组件库 | 前端测试 |
| **成员2** | 后端 | FastAPI服务、数据库、核心API | API文档 |
| **成员3** | 全栈 | 架构设计、认证系统、AI算法 | DevOps部署 |
| **成员4** | 移动端 | React Native移动端开发 | 移动端测试 |

---

## Phase 1: 项目初始化（当前阶段）

### 阶段目标
搭建完整的项目基础架构，包括Monorepo结构、各端脚手架、共享包、代码规范。

---

### 成员3（全栈）- 架构师职责

**优先级：最高（其他成员依赖此任务）**

| 序号 | 任务 | 详细说明 | 交付物 | 状态 |
|------|------|----------|--------|------|
| 1.1 | Monorepo项目结构搭建 | 使用pnpm workspace创建monorepo结构，配置workspace协议 | 项目根目录配置文件、workspace配置 | 待开始 |
| 1.2 | TypeScript项目配置 | 创建共享的tsconfig基础配置，各包继承使用 | `packages/types/tsconfig.base.json` | 待开始 |
| 1.3 | ESLint + Prettier配置 | 配置前端代码规范，支持TypeScript/React/React Native | `.eslintrc.js`、`.prettierrc` | 待开始 |
| 1.4 | 共享类型包初始化 | 创建`@abandon/types`包，定义核心类型 | `packages/types/` 目录结构 | 待开始 |
| 1.5 | 共享工具包初始化 | 创建`@abandon/utils`包，放置通用工具函数 | `packages/utils/` 目录结构 | 待开始 |
| 1.6 | Git提交规范配置 | 配置commitlint + husky，规范提交信息 | `.commitlintrc.js`、`.husky/` | 待开始 |
| 1.7 | 项目README编写 | 编写项目说明、启动指南、开发规范 | `README.md` 更新 | 待开始 |

**预计产出文件结构：**
```
Abandon/
├── package.json              # monorepo根配置
├── pnpm-workspace.yaml       # workspace配置
├── tsconfig.base.json        # 共享TS配置
├── .eslintrc.js              # ESLint配置
├── .prettierrc               # Prettier配置
├── .commitlintrc.js          # 提交规范配置
├── packages/
│   ├── types/                # @abandon/types
│   └── utils/                # @abandon/utils
└── README.md
```

---

### 成员2（后端）

**依赖：成员3完成1.1后开始**

| 序号 | 任务 | 详细说明 | 交付物 | 状态 |
|------|------|----------|--------|------|
| 2.1 | FastAPI项目初始化 | 创建`services/api/`目录，初始化FastAPI项目结构 | FastAPI基础项目 | 待开始 |
| 2.2 | 项目结构设计 | 设计API项目目录结构（routers/models/schemas/services等） | 目录结构、`__init__.py` | 待开始 |
| 2.3 | 依赖管理配置 | 使用Poetry或pip-tools配置项目依赖 | `pyproject.toml`或`requirements.txt` | 待开始 |
| 2.4 | 数据库连接配置 | 配置SQLAlchemy异步引擎、PostgreSQL连接 | `database.py`、连接池配置 | 待开始 |
| 2.5 | Redis连接配置 | 配置Redis异步客户端连接 | `cache.py`、Redis配置 | 待开始 |
| 2.6 | API路由骨架 | 创建API路由骨架结构（users/words/learning等模块） | `routers/`目录 | 待开始 |
| 2.7 | 配置管理 | 使用Pydantic Settings管理环境变量配置 | `config.py`、`.env.example` | 待开始 |
| 2.8 | 日志配置 | 配置Python logging，支持结构化日志输出 | `logging_config.py` | 待开始 |
| 2.9 | 健康检查接口 | 实现基础健康检查API `/health` | `routers/health.py` | 待开始 |
| 2.10 | API文档配置 | 配置FastAPI自动文档（Swagger/ReDoc） | 文档访问配置 | 待开始 |

**预计产出文件结构：**
```
services/api/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI入口
│   ├── config.py            # 配置管理
│   ├── database.py          # 数据库连接
│   ├── cache.py             # Redis连接
│   ├── routers/
│   │   ├── __init__.py
│   │   ├── health.py        # 健康检查
│   │   ├── users.py         # 用户模块（骨架）
│   │   ├── words.py         # 词库模块（骨架）
│   │   └── learning.py      # 学习模块（骨架）
│   ├── models/              # SQLAlchemy模型
│   ├── schemas/             # Pydantic模型
│   ├── services/            # 业务逻辑
│   └── utils/               # 工具函数
├── tests/
├── pyproject.toml           # 依赖配置
├── .env.example             # 环境变量示例
└── README.md
```

---

### 成员1（前端）

**依赖：成员3完成1.1-1.4后开始**

| 序号 | 任务 | 详细说明 | 交付物 | 状态 |
|------|------|----------|--------|------|
| 3.1 | React Web项目初始化 | 使用Vite创建React TypeScript项目`apps/web/` | React项目骨架 | 待开始 |
| 3.2 | 项目配置 | 配置Vite、TypeScript、路径别名 | `vite.config.ts`、`tsconfig.json` | 待开始 |
| 3.3 | 目录结构设计 | 设计前端目录结构（components/pages/hooks/store等） | 目录结构 | 待开始 |
| 3.4 | 状态管理配置 | 配置Zustand或Redux Toolkit状态管理 | store配置文件 | 待开始 |
| 3.5 | 路由配置 | 配置React Router，创建路由骨架 | `router/`目录 | 待开始 |
| 3.6 | 样式方案配置 | 配置TailwindCSS或Styled Components | 样式配置文件 | 待开始 |
| 3.7 | API请求封装 | 配置Axios/Fetch实例、请求拦截器、错误处理 | `api/`目录 | 待开始 |
| 3.8 | 共享类型引用 | 配置引用`@abandon/types`包 | 包引用配置 | 待开始 |
| 3.9 | 基础布局组件 | 创建App基础布局组件（Header/Sidebar等骨架） | `components/layout/` | 待开始 |
| 3.10 | 登录页面骨架 | 创建登录/注册页面HTML结构（暂无功能） | `pages/auth/` | 待开始 |

**预计产出文件结构：**
```
apps/web/
├── public/
├── src/
│   ├── main.tsx            # 入口文件
│   ├── App.tsx             # 根组件
│   ├── vite-env.d.ts
│   ├── api/
│   │   ├── client.ts       # Axios实例
│   │   └── index.ts
│   ├── components/
│   │   └── layout/
│   │       ├── Header.tsx
│   │       └── Sidebar.tsx
│   ├── pages/
│   │   ├── auth/
│   │   │   ├── Login.tsx
│   │   │   └── Register.tsx
│   │   └── Home.tsx
│   ├── router/
│   │   └── index.tsx
│   ├── store/
│   │   └── index.ts
│   └── styles/
│       └── global.css
├── package.json
├── vite.config.ts
├── tsconfig.json
└── tailwind.config.js
```

---

### 成员4（移动端）

**依赖：成员3完成1.1-1.4后开始**

| 序号 | 任务 | 详细说明 | 交付物 | 状态 |
|------|------|----------|--------|------|
| 4.1 | Expo项目初始化 | 使用`create-expo-app`创建项目`apps/mobile/` | Expo项目骨架 | 待开始 |
| 4.2 | TypeScript配置 | 配置React Native TypeScript | `tsconfig.json` | 待开始 |
| 4.3 | 目录结构设计 | 设计RN目录结构（screens/components/navigation等） | 目录结构 | 待开始 |
| 4.4 | 导航系统配置 | 配置React Navigation，创建Tab/Stack导航骨架 | `navigation/`目录 | 待开始 |
| 4.5 | 状态管理配置 | 配置Zustand状态管理（与Web端保持一致） | store配置文件 | 待开始 |
| 4.6 | 样式方案配置 | 配置NativeWind(TailwindCSS for RN)或Styled Components | 样式配置 | 待开始 |
| 4.7 | API请求封装 | 配置Axios实例、请求拦截器（复用Web端逻辑） | `api/`目录 | 待开始 |
| 4.8 | 共享类型引用 | 配置引用`@abandon/types`包 | 包引用配置 | 待开始 |
| 4.9 | 安全区域配置 | 配置react-native-safe-area-context | 安全区域组件 | 待开始 |
| 4.10 | 登录页面骨架 | 创建登录/注册页面结构（暂无功能） | `screens/auth/` | 待开始 |
| 4.11 | 底部Tab布局 | 创建底部Tab导航布局 | Tab导航配置 | 待开始 |

**预计产出文件结构：**
```
apps/mobile/
├── app/
│   ├── _layout.tsx         # 根布局
│   ├── index.tsx           # 首页
│   ├── (auth)/
│   │   ├── _layout.tsx
│   │   ├── login.tsx
│   │   └── register.tsx
│   └── (tabs)/
│       ├── _layout.tsx     # Tab布局
│       ├── home.tsx
│       ├── learn.tsx
│       ├── profile.tsx
│       └── settings.tsx
├── components/
│   └── ui/                 # 基础UI组件
├── api/
│   └── client.ts
├── store/
│   └── index.ts
├── types/
│   └── index.ts
├── app.json
├── package.json
├── tsconfig.json
└── tailwind.config.js
```

---

## Phase 1 任务依赖关系

```
成员3 (架构搭建)
    │
    ├── 1.1 Monorepo结构 ──────────────────┬──→ 成员2 开始 2.1
    │                                      │
    ├── 1.2-1.5 共享包配置 ────────────────┼──→ 成员1 开始 3.1
    │                                      │
    │                                      └──→ 成员4 开始 4.1
    │
    ├── 1.6 Git规范配置 (可并行)
    │
    └── 1.7 README (最后完成)

成员2 (后端) ←── 等待1.1完成
    │
    └── 2.1-2.10 独立完成，无外部依赖

成员1 (前端Web) ←── 等待1.1-1.4完成
    │
    └── 3.1-3.10 独立完成，无外部依赖

成员4 (移动端) ←── 等待1.1-1.4完成
    │
    └── 4.1-4.11 独立完成，无外部依赖
```

---

## Phase 1 完成标准

| 检查项 | 标准 |
|--------|------|
| Monorepo结构 | `pnpm install` 成功，所有包可正常安装 |
| TypeScript | 所有包TypeScript编译无错误 |
| ESLint/Prettier | `pnpm lint` 执行成功 |
| Web端 | `pnpm --filter web dev` 启动成功，显示页面 |
| Mobile端 | `pnpm --filter mobile start` 启动成功，Expo可运行 |
| API端 | `uvicorn app.main:app` 启动成功，`/health` 返回200 |
| 共享包 | `@abandon/types`、`@abandon/utils` 可被其他包引用 |

---

## Phase 2: 基础设施（当前阶段）

### 阶段目标
完成数据库设计、认证系统、核心API实现、前端UI组件库搭建。

---

### 成员2（后端）✅ 已完成

| 序号 | 任务 | 详细说明 | 交付物 | 状态 |
|------|------|----------|--------|------|
| 2.1 | 数据库Schema设计 | 设计用户、词库、学习记录等核心表结构 | `models/user.py`, `models/word.py`, `models/learning.py` | ✅ 完成 |
| 2.2 | 用户模块API | 实现注册、登录、Token刷新、用户信息管理等接口 | `routers/users.py`, `services/user.py` | ✅ 完成 |
| 2.3 | 词库模块API | 实现词汇/词书CRUD、标签管理、用户词书管理 | `routers/words.py`, `services/word.py` | ✅ 完成 |
| 2.4 | 学习模块API | 实现今日词汇、复习提交、统计、成就等接口 | `routers/learning.py`, `services/learning.py` | ✅ 完成 |
| 2.5 | SM-2算法实现 | 实现SM-2间隔重复算法计算复习时间 | `services/learning.py` - calculate_sm2() | ✅ 完成 |
| 2.6 | Alembic数据库迁移 | 配置Alembic迁移工具，生成初始迁移脚本 | `alembic/` 目录 | 待开始 |
| 2.7 | API单元测试 | 编写核心API的单元测试 | `tests/` 目录 | 待开始 |

---

### 成员3（全栈）

**依赖：成员2完成2.1-2.5后开始认证联调**

| 序号 | 任务 | 详细说明 | 交付物 | 状态 |
|------|------|----------|--------|------|
| 3.1 | JWT认证完善 | 完善Token刷新机制、Token黑名单（Redis存储） | `services/auth.py` 增强 | 待开始 |
| 3.2 | OAuth2.0集成 | 集成Google/GitHub第三方登录 | `routers/oauth.py` | 待开始 |
| 3.3 | API安全中间件 | 实现请求限流、IP白名单、请求日志 | `middleware/` 目录 | 待开始 |
| 3.4 | 词库数据导入脚本 | 编写词汇数据导入脚本（CSV/JSON格式） | `scripts/import_words.py` | 待开始 |
| 3.5 | 预置词书数据 | 创建四级/六级/考研等预置词书数据 | `data/` 目录 | 待开始 |

---

### 成员1（前端）

**依赖：成员3完成Monorepo结构后开始**

| 序号 | 任务 | 详细说明 | 交付物 | 状态 |
|------|------|----------|--------|------|
| 1.1 | UI组件库初始化 | 创建`packages/ui/`共享组件库 | 组件库目录结构 | 待开始 |
| 1.2 | 基础组件开发 | 开发Button、Input、Card、Modal等基础组件 | `packages/ui/components/` | 待开始 |
| 1.3 | 登录注册页面 | 实现登录/注册页面UI与逻辑 | `apps/web/src/pages/auth/` | 待开始 |
| 1.4 | API请求封装 | 封装Axios实例、请求/响应拦截器、错误处理 | `apps/web/src/api/` | 待开始 |
| 1.5 | 认证状态管理 | 实现用户登录状态、Token存储与刷新 | `apps/web/src/store/auth.ts` | 待开始 |
| 1.6 | 路由守卫 | 实现登录状态校验、路由重定向 | `apps/web/src/router/guards.ts` | 待开始 |

---

### 成员4（移动端）

**依赖：成员3完成Monorepo结构后开始**

| 序号 | 任务 | 详细说明 | 交付物 | 状态 |
|------|------|----------|--------|------|
| 4.1 | UI组件库集成 | 引用`@abandon/ui`共享组件库 | 包引用配置 | 待开始 |
| 4.2 | 基础UI组件 | 开发RN专用基础组件（Button、Input等） | `apps/mobile/components/ui/` | 待开始 |
| 4.3 | 登录注册页面 | 实现移动端登录/注册页面 | `apps/mobile/app/(auth)/` | 待开始 |
| 4.4 | 导航完善 | 完善Stack/Tab导航结构 | `apps/mobile/app/_layout.tsx` | 待开始 |
| 4.5 | API请求封装 | 封装移动端API请求（复用Web端逻辑） | `apps/mobile/api/` | 待开始 |
| 4.6 | 认证状态管理 | 实现移动端认证状态管理 | `apps/mobile/store/auth.ts` | 待开始 |

---

## Phase 2 任务依赖关系

```
成员2 (后端) ────✅ 2.1-2.5 已完成 ────→ 成员3 开始 3.1-3.2
         │
         └──→ 成员1、成员4 开始前端开发

成员3 (全栈)
    ├── 3.1-3.3 认证与安全（依赖后端API）
    └── 3.4-3.5 数据导入脚本（独立）

成员1 (前端Web)
    └── 1.1-1.6 独立完成，依赖成员3的Monorepo结构

成员4 (移动端)
    └── 4.1-4.6 独立完成，依赖成员3的Monorepo结构
```

---

## Phase 2 完成标准

| 检查项 | 标准 |
|--------|------|
| 数据库 | 所有表创建成功，Alembic迁移可执行 |
| 用户API | 注册/登录/Token刷新正常工作 |
| 词库API | 词汇/词书CRUD正常工作 |
| 学习API | 复习提交、统计接口正常工作 |
| 认证系统 | JWT/OAuth认证正常工作 |
| Web端 | 登录注册页面可正常使用 |
| Mobile端 | 登录注册页面可正常使用 |

---

## Phase 3-6 规划（待Phase 2完成后细化）

---

## 协作规范

### 代码规范
- 前端：TypeScript + ESLint + Prettier
- 后端：Python + Black + Ruff
- 提交信息：Conventional Commits

### 分支策略
```
main        - 生产环境
develop     - 开发环境
feature/*   - 功能分支
hotfix/*    - 紧急修复
```

### 每日站会同步
- 每日同步进度
- 阻塞问题及时上报
- 依赖变更提前通知