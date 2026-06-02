# dxx — AI 英语口语陪练

基于 AI 的实时英语口语陪练产品。前端 Next.js 16 + 后端 FastAPI，支持实时语音对话、语法纠错、发音评估。

---

## 技术栈

| 层 | 技术 | 备注 |
|---|------|------|
| 前端框架 | Next.js 16 (App Router) + React 19 | Turbopack 开发服务器 |
| 前端语言 | TypeScript 5.9 | 严格模式 |
| UI 样式 | Tailwind CSS 4 + Radix UI | 组件库 |
| 状态管理 | Zustand 5 | 轻量、composable |
| 数据请求 | TanStack React Query 5 | 缓存、自动刷新 |
| 后端框架 | FastAPI 0.115 | Python 3.12，全异步 |
| ORM | SQLAlchemy 2.0 (async) | PostgreSQL 16 |
| 数据库 | PostgreSQL 16 + Redis 7 | 主库 + 缓存/会话 |
| AI LLM | Claude API (Anthropic) | 对话生成 |
| AI STT | Deepgram | 语音转文字 |
| AI TTS | ElevenLabs | 文字转语音 |
| AI 评估 | Azure Speech Assessment | 发音评分 |
| 容器化 | Docker Compose | 本地开发环境 |

---

## 环境要求

- **Node.js** ≥ 20
- **Python** ≥ 3.10
- **PostgreSQL** 16
- **Redis** 7
- **Homebrew**（macOS 包管理）

### 一键安装（macOS）

```bash
brew install python@3.12 postgresql@16 redis
brew services start postgresql@16 redis
createuser -s dxx
createdb -O dxx dxx
```

---

## 快速开始

### 1. 克隆项目

```bash
cd dxx
```

### 2. 配置前端

前端无需额外配置，默认连接 `localhost:8000` API。

修改 API 地址可在 `src/services/api-client.ts` 和 `src/hooks/useWebSocket.ts` 中调整环境变量：

```bash
# .env.local (可选)
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_WS_URL=ws://localhost:8000/ws/dialogue
```

### 3. 配置后端

```bash
cd backend

# 创建虚拟环境
python3.12 -m venv .venv
source .venv/bin/activate

# 安装依赖
pip install -r requirements.txt

# 配置环境变量（至少配置 ANTHROPIC_API_KEY）
cp .env.example .env
vim .env
```

### 4. 初始化数据库

```bash
source .venv/bin/activate
alembic upgrade head
```

或者直接通过模型建表：

```bash
PYTHONPATH=. python -c "
import asyncio
from app.infrastructure.persistence.database import engine
from app.infrastructure.persistence.models import Base

async def init():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

asyncio.run(init())
"
```

### 5. 启动服务

**终端 1 — 前端：**

```bash
npm run dev          # http://localhost:3000
```

**终端 2 — 后端：**

```bash
cd backend
source .venv/bin/activate
PYTHONPATH=. uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### 6. 用 Docker Compose 启动（可选）

```bash
cd backend
docker-compose up -d   # 启动 PostgreSQL + Redis + API
```

---

## 环境变量

创建 `backend/.env`：

```env
# ---- 必填 ----
SECRET_KEY=<your-random-secret>
ANTHROPIC_API_KEY=sk-ant-xxx
DEEPGRAM_API_KEY=<your-deepgram-key>
ELEVENLABS_API_KEY=<your-elevenlabs-key>
AZURE_SPEECH_KEY=<your-azure-key>
AZURE_SPEECH_REGION=eastus

# ---- 数据库 ----
DATABASE_URL=postgresql+asyncpg://dxx:dxx@localhost:5432/dxx
DATABASE_URL_SYNC=postgresql://dxx:dxx@localhost:5432/dxx
REDIS_URL=redis://localhost:6379/0
REDIS_CACHE_URL=redis://localhost:6379/1

# ---- 可选 ----
CORS_ORIGINS=http://localhost:3000
RATE_LIMIT_PER_MIN_AI=20
```

---

## 项目结构

```
dxx/
├── src/                          # 前端源码
│   ├── app/
│   │   ├── (auth)/login/         # 登录页
│   │   ├── (auth)/register/      # 注册页
│   │   ├── (dashboard)/home/     # 首页
│   │   ├── (dashboard)/practice/ # 练习页
│   │   │   ├── [id]/page.tsx     # 对话界面（核心）
│   │   │   └── report/page.tsx   # 评估报告
│   │   ├── (dashboard)/scenarios/# 场景选择
│   │   ├── (dashboard)/profile/  # 个人中心
│   │   └── layout.tsx            # 根布局
│   ├── components/
│   │   ├── dialogue/             # 对话组件
│   │   │   ├── CorrectionOverlay # 纠错浮层
│   │   │   └── VoiceWaveform     # 语音波形
│   │   └── ui/                   # 通用 UI 组件
│   ├── hooks/
│   │   ├── useWebSocket.ts       # WebSocket 实时对话
│   │   ├── useAudioRecorder.ts   # 音频录制
│   │   └── useAudioPlayer.ts     # 音频播放
│   ├── services/
│   │   └── api-client.ts         # REST API 客户端
│   ├── stores/
│   │   ├── auth.store.ts         # 认证状态
│   │   └── dialogue.store.ts     # 对话状态
│   └── types/
│       ├── api.ts                # API 通用类型
│       ├── dialogue.ts           # 对话类型定义
│       └── user.ts               # 用户类型定义
│
├── backend/                      # 后端源码
│   ├── app/
│   │   ├── main.py               # FastAPI 入口 + WebSocket
│   │   ├── config.py             # 配置管理（Pydantic Settings）
│   │   ├── api/v1/
│   │   │   ├── router.py         # API 路由聚合
│   │   │   ├── auth.py           # 认证接口
│   │   │   ├── users.py          # 用户接口
│   │   │   ├── scenarios.py      # 场景接口
│   │   │   ├── conversations.py  # 对话历史接口
│   │   │   ├── practice.py       # 练习会话接口
│   │   │   └── assessment.py     # 评估接口
│   │   ├── core/
│   │   │   ├── security.py       # JWT + 密码哈希
│   │   │   └── deps.py           # 依赖注入
│   │   ├── schemas/              # Pydantic 请求/响应模型
│   │   ├── domain/
│   │   │   ├── interfaces/       # AI Provider 抽象接口
│   │   │   │   ├── llm_provider.py
│   │   │   │   ├── stt_provider.py
│   │   │   │   ├── tts_provider.py
│   │   │   │   └── assessment_provider.py
│   │   │   └── services/
│   │   │       └── dialogue_service.py   # 对话编排引擎
│   │   └── infrastructure/
│   │       ├── persistence/
│   │       │   ├── database.py   # 数据库连接
│   │       │   ├── models/       # ORM 模型
│   │       │   └── repositories/ # 数据仓库
│   │       ├── providers/        # AI Provider 实现
│   │       │   ├── claude_provider.py
│   │       │   ├── deepgram_provider.py
│   │       │   ├── elevenlabs_provider.py
│   │       │   ├── azure_assessment_provider.py
│   │       │   └── factory.py
│   │       └── websocket/
│   │           └── dialogue_ws.py # WebSocket 实时对话
│   ├── alembic/                  # 数据库迁移
│   ├── docker/                   # Docker 配置
│   ├── tests/                    # 测试
│   ├── docker-compose.yml
│   └── requirements.txt
│
└── package.json
```

---

## 核心设计决策

### 1. Provider 抽象层

所有 AI 能力（LLM/STT/TTS/评估）均通过抽象接口接入：

```python
# 接口保持不变
class LLMProvider(ABC):
    async def generate_response(self, context: DialogueContext, stream: bool) -> AsyncIterator[LLMResponse]
    async def generate_correction(self, user_text: str, context: DialogueContext) -> list[dict]

# Phase 1: 单模型调用
class ClaudeProvider(LLMProvider): ...

# Phase 4: 多 Agent 编排（实现同一接口）
class AgentOrchestrator(LLMProvider): ...
```

Provider 由配置文件选择：

```env
LLM_PROVIDER=claude    # claude | openai | deepseek
STT_PROVIDER=deepgram  # deepgram | azure | whisper
TTS_PROVIDER=elevenlabs# elevenlabs | azure | openai
```

### 2. WebSocket 实时对话协议

```
客户端 → 服务器:
  {"type":"audio_chunk", "payload":{"data":"<base64>"}}
  {"type":"stop_speaking", "payload":{}}
  {"type":"end_session", "payload":{}}

服务器 → 客户端:
  {"type":"transcript", "payload":{"text":"..."}}
  {"type":"ai_response", "payload":{"text":"...","corrections":[...]}}
  {"type":"audio_ready", "payload":{"audioData":"<base64>"}}
  {"type":"correction", "payload":{"corrections":[...]}}
```

### 3. 数据库选型

- **PostgreSQL**: 主数据库（用户/对话/场景/评估）
- **Redis**: 会话缓存 + 限流计数器
- **MongoDB**（预留）: 大规模事件/日志存储

### 4. 演进路线

| Phase | 功能 |
|-------|------|
| **Phase 1** (当前) | 单模型对话 + STT/LLM/TTS 管道 |
| **Phase 2** | 评估系统 + 学习进度追踪 |
| **Phase 3** | 移动端适配 + PWA |
| **Phase 4** | Multi-Agent 编排（TeacherAgent + DialogueAgent + AssessorAgent） |

---

## 常用命令

```bash
# ---- 前端 ----
npm run dev           # 启动开发服务器
npm run build         # 构建生产版本
npm run lint          # ESLint 检查

# ---- 后端 ----
source .venv/bin/activate

# 启动 API
PYTHONPATH=. uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

# 数据库迁移
alembic upgrade head          # 升级到最新
alembic revision --autogenerate -m "描述"  # 生成新迁移

# 测试
pytest -v                    # 运行全部测试
pytest tests/unit/ -v        # 只运行单元测试

# ---- 基础设施 ----
brew services start postgresql@16 redis   # 启动数据库
brew services stop postgresql@16 redis    # 停止数据库
docker-compose up -d                      # Docker 全栈启动
```

---

## API 文档

开发环境启动后访问 http://localhost:8000/docs 查看 Swagger 交互式文档。

主要端点：

| Method | Path | Auth | 说明 |
|--------|------|------|------|
| POST | /api/v1/auth/register | - | 注册 |
| POST | /api/v1/auth/login | - | 登录 |
| POST | /api/v1/auth/refresh | - | 刷新 Token |
| GET | /api/v1/users/me | Bearer | 当前用户 |
| PATCH | /api/v1/users/me | Bearer | 更新资料 |
| GET | /api/v1/users/me/progress | Bearer | 学习统计 |
| GET | /api/v1/scenarios | - | 场景列表 |
| GET | /api/v1/scenarios/:id | - | 场景详情 |
| GET | /api/v1/conversations | Bearer | 对话历史 |
| GET | /api/v1/conversations/:id | Bearer | 对话详情 |
| DELETE | /api/v1/conversations/:id | Bearer | 删除对话 |
| POST | /api/v1/practice/start | Bearer | 创建练习会话 |
| GET | /api/v1/assessments | Bearer | 评估列表 |
| GET | /api/v1/assessments/:id | Bearer | 评估详情 |
| WS | /ws/dialogue | Bearer | 实时对话 |

---

## 架构图

```
┌─────────────────────────────────────────────┐
│                    Frontend                   │
│  Next.js 16 + React 19 + Zustand + Tailwind │
│       Port 3000                              │
└──────────────┬──────────────────────────────┘
               │ HTTP/WS
               ▼
┌──────────────────────────────────────────────┐
│                 API Gateway                   │
│          FastAPI (Port 8000)                  │
│  ┌──────────────────────────────────────┐    │
│  │       REST API    │    WebSocket     │    │
│  │  /api/v1/*        │   /ws/dialogue   │    │
│  └────────┬──────────┴──────┬───────────┘    │
│           │                 │                │
│  ┌────────▼─────────────────▼───────────┐    │
│  │         Dialogue Service             │    │
│  │    STT → LLM → TTS Pipeline          │    │
│  └────────┬─────────────────────────────┘    │
└───────────┼──────────────────────────────────┘
            │
    ┌───────┴────────┐
    ▼                ▼
┌────────┐   ┌──────────────┐
│PostgreSQL│  │ AI Providers │
│ + Redis │  │ Claude/DG/EL │
└────────┘   └──────────────┘
```
