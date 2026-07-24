# Linux 安全攻防智能体实训平台

> AI 驱动的沉浸式 Linux 安全事件应急响应训练系统

基于多智能体（Multi-Agent）系统，构建沉浸式 Linux 安全攻防实训平台。学员面对 AI 驱动的 NPC 智能体（领导、同事、媒体）营造的逼真安全事件场景，在 2 小时限时压力下完成：
**系统排查 → 溯源取证 → 安全加固 → 应急响应** 全流程训练。

---

## 系统架构

```
┌───────────────┐    ┌───────────────┐    ┌──────────────────┐
│  Next.js 前端  │◄──►│  FastAPI 后端  │◄──►│  沙箱 (模拟/Docker)│
│  (Terminal +   │    │  (REST + WS)  │    │  (Linux 训练环境) │
│   剧情面板)     │    │               │    │                  │
└───────────────┘    └───────┬───────┘    └──────────────────┘
                             │
                    ┌────────▼────────┐
                    │  AI 智能体系统   │
                    │  (LLM API 或     │
                    │   Mock 模式)     │
                    └─────────────────┘
```

## 技术栈

| 层 | 技术 | 说明 |
|----|------|------|
| 前端 | Next.js 14 + TypeScript + Tailwind CSS | xterm.js 终端 + 剧情面板 |
| 后端 | Python FastAPI + Uvicorn | REST API + WebSocket |
| 数据库 | **SQLite** (默认) / PostgreSQL | 无需安装，自动创建 |
| AI 框架 | LLM API / **Mock 模式** (默认) | 无 API Key 也可运行 |
| 沙箱 | **命令模拟** (默认) / Docker | 无 Docker 也可运行 |
| 状态管理 | Zustand | 前端全局状态 |

---

## 快速开始（本地开发）

### 前置要求

- Python >= 3.11
- Node.js >= 18
- （可选）Docker Desktop — 启用真实沙箱环境
- （可选）LLM API Key — 启用智能 NPC 对话

### 1. 安装依赖

```bash
# 后端
cd backend
pip install -r requirements.txt

# 前端
cd ../frontend
npm install
```

### 2. 配置环境变量（可选）

默认配置零依赖即可运行（SQLite + 模拟沙箱 + Mock LLM）。
如需接入真实 LLM，编辑 `backend/.env`：

```bash
cd backend
cp ../.env.example .env
# 编辑 .env 文件，例如：
# LLM_PROVIDER=openai
# LLM_API_KEY=sk-your-api-key-here
```

### 3. 启动服务

需要**同时启动**后端和前端：

```bash
# 终端 1：启动后端 (http://localhost:8000)
cd backend
PYTHONIOENCODING=utf-8 uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# 终端 2：启动前端 (http://localhost:3000)
cd frontend
npx next dev --port 3000
```

> **Windows 提示**：`PYTHONIOENCODING=utf-8` 解决 GBK 编码问题，如无乱码可省略。

### 4. 打开浏览器

- **训练平台**: http://localhost:3000
- **API 文档**: http://localhost:8000/docs
- **健康检查**: http://localhost:8000/health

---

## 启动与关闭

### 一键启动（推荐）

| 环境 | 命令 |
|------|------|
| **cmd.exe** (命令提示符) | 双击 `start.bat` |
| **PowerShell** | `.\start.ps1` |

### 一键关闭

| 环境 | 命令 |
|------|------|
| **cmd.exe** (命令提示符) | 双击 `stop.bat` |
| **PowerShell** | `.\stop.ps1` |

### 手动启动（两个终端）

```bash
# 终端 1：启动后端 (http://localhost:8000)
cd backend
set PYTHONIOENCODING=utf-8
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# 终端 2：启动前端 (http://localhost:3000)
cd frontend
npx next dev --port 3000
```

> **Windows 提示**：`set PYTHONIOENCODING=utf-8` 解决 GBK 编码问题，如无乱码可省略。

### 手动关闭

```bash
taskkill /f /im uvicorn.exe    # 关闭后端
taskkill /f /im node.exe       # 关闭前端
```

### 查看运行状态

```bash
# 检查后端
curl http://localhost:8000/health

# 检查前端（返回 200 即正常）
curl -o /dev/null -w "%{http_code}" http://localhost:3000
```

---

## 项目结构

```
project1/
├── backend/                    # Python FastAPI 后端
│   ├── app/
│   │   ├── main.py             # 应用入口
│   │   ├── config.py           # 全局配置
│   │   ├── api/                # REST + WebSocket 路由
│   │   │   ├── training.py     # 训练会话 API
│   │   │   ├── scenario.py     # 剧情控制 API
│   │   │   ├── sandbox.py      # 沙箱管理 API
│   │   │   ├── evaluation.py   # 评估 API
│   │   │   └── websocket.py    # WebSocket 终端交互
│   │   ├── agents/             # AI 智能体
│   │   │   ├── base_agent.py           # Agent 基类
│   │   │   ├── scenario_engine.py      # 剧情引擎 (FSM)
│   │   │   ├── knowledge_mapper.py     # 知识映射引擎
│   │   │   ├── npc_leader.py           # 领导 NPC
│   │   │   ├── npc_colleague.py        # 同事 NPC
│   │   │   ├── npc_media.py            # 媒体 NPC
│   │   │   └── evaluator.py            # 评估智能体
│   │   ├── core/               # 核心逻辑
│   │   │   ├── state_machine.py        # 有限状态机
│   │   │   ├── knowledge_graph.py      # 安全知识图谱
│   │   │   └── report_generator.py     # 报告生成器
│   │   ├── models/             # SQLAlchemy 数据模型
│   │   ├── schemas/            # Pydantic 请求/响应模型
│   │   ├── services/           # 业务服务
│   │   │   ├── docker_manager.py       # Docker 容器管理
│   │   │   ├── sandbox_service.py      # 沙箱服务
│   │   │   └── llm_service.py          # LLM 调用封装
│   │   └── db/                 # 数据库配置
│   ├── tasks/                  # Celery 异步任务
│   ├── tests/                  # 测试用例
│   ├── training.db             # SQLite 数据库（自动生成）
│   ├── requirements.txt
│   └── Dockerfile
│
├── frontend/                   # Next.js 前端
│   ├── src/
│   │   ├── app/
│   │   │   ├── page.tsx                 # 首页 / 登录
│   │   │   ├── layout.tsx               # 根布局
│   │   │   ├── training/
│   │   │   │   ├── new/page.tsx          # 创建新训练
│   │   │   │   └── [session_id]/page.tsx # 训练主界面
│   │   │   └── report/
│   │   │       └── [session_id]/page.tsx # 训练报告
│   │   ├── components/                  # UI 组件
│   │   │   ├── Terminal/                # xterm.js 终端
│   │   │   ├── ScenarioPanel/           # 剧情面板
│   │   │   ├── NPCNotification/         # NPC 弹窗通知
│   │   │   ├── KnowledgeCard/           # 知识卡片弹窗
│   │   │   ├── Timer/                   # 2小时倒计时
│   │   │   ├── Dashboard/               # 系统仪表盘
│   │   │   ├── DecisionModal/           # 剧情分支决策
│   │   │   └── SandboxStatus/           # 沙箱状态指示
│   │   ├── lib/
│   │   │   ├── api.ts          # API 客户端
│   │   │   ├── websocket.ts    # WebSocket 客户端
│   │   │   └── state.ts        # Zustand 全局状态
│   │   └── types/              # TypeScript 类型定义
│   ├── package.json
│   └── Dockerfile
│
├── sandbox/                    # Docker 沙箱镜像
│   ├── Dockerfile              # 基于 Ubuntu 22.04
│   ├── scripts/
│   │   ├── entrypoint.sh               # 容器入口
│   │   ├── setup_vulnerabilities.sh    # 预设漏洞场景
│   │   ├── inject_malware.sh           # 模拟恶意进程
│   │   └── generate_logs.sh            # 伪造攻击日志
│   └── scenarios/
│       └── webserver_hack/     # Web服务器被黑场景
│           ├── config.yaml
│           └── init.sh
│
├── docker-compose.yml          # Docker Compose 编排
├── .env.example                # 环境变量模板
└── README.md
```

---

## 运行模式

本项目支持**零依赖运行**和**增强模式**两种方式：

### 🏠 默认模式（零依赖）

| 组件 | 模式 | 说明 |
|------|------|------|
| 数据库 | SQLite | 自动创建 `backend/training.db` |
| LLM | Mock | 基于关键词的预设回复，无需 API Key |
| 沙箱 | 命令模拟 | 常见命令返回模拟输出（SUID排查/日志分析等） |

**适合**：快速演示、前端开发、体验流程

### 🚀 增强模式

```bash
# 编辑 backend/.env
DOCKER_ENABLED=true              # 启用真实 Docker 沙箱
LLM_PROVIDER=openai              # 接入真实 LLM
LLM_API_KEY=sk-your-key
LLM_MODEL=gpt-4o
DATABASE_URL=sqlite+aiosqlite:///./training.db  # 或使用 PostgreSQL
```

**适合**：完整训练体验、安全培训

---

## 训练场景

### Web 服务器被黑事件

**背景：** 某关键基础设施单位的 Web 服务器被黑客入侵，首页被篡改。领导要求你在 2 小时内完成应急处置。

**训练流程：**
1. **系统排查** — 发现 SUID 提权文件、异常进程、后门账户
2. **溯源取证** — 分析 SSH 日志、Web 日志、系统审计日志
3. **安全加固** — 修复漏洞、加固配置、设置防火墙
4. **报告总结** — 生成安全事件报告

**NPC 系统：**
| NPC | 角色 | 作用 |
|-----|------|------|
| 领导（王主管） | 安全主管 | 制造时间压力，不断催促 |
| 同事（张工） | 运维工程师 | 提供技术线索，卡住时提示 |
| 记者（李记者） | 调查记者 | 危机分支中施加舆论压力 |

**关键命令（可在终端输入）：**
```bash
find / -perm -4000              # 排查 SUID 提权文件
ps aux                          # 查看异常进程
ss -tlnp                        # 查看监听端口
last / lastb                    # 查看登录日志
cat /etc/passwd                 # 检查异常用户
journalctl -u sshd              # SSH 日志审计
rpm -Va                         # 文件完整性校验（RPM）
iptables -L                     # 查看防火墙规则
sestatus                        # 查看 SELinux 状态
```

---

## 核心功能

- [x] **终端模拟器** — 基于 xterm.js 的 Web 终端，真实命令交互
- [x] **剧情引擎** — 有限状态机驱动的分支剧情（含失败/危机分支）
- [x] **NPC 系统** — 3 个 AI 驱动的 NPC 角色，实时对话
- [x] **知识映射** — 自动识别命令并展开安全知识点
- [x] **实时仪表盘** — 系统状态可视化（CPU/内存/进程/网络）
- [x] **2 小时倒计时** — 限时压力训练，超时触发危机模式
- [x] **自动评估** — 多维度评分（完整度/正确性/效率/安全意识）
- [x] **报告生成** — 安全事件报告自动生成

---

## 开发计划

### 第一阶段：MVP ✅
- 项目骨架搭建（FastAPI + Next.js + Docker）
- 基础 Docker 沙箱 / 命令模拟
- 终端模拟器（xterm.js + WebSocket）
- 剧情引擎（FSM 状态机）
- 三个 NPC 智能体
- 知识映射引擎（12+ 匹配模式）
- 实时仪表盘

### 第二阶段：完整功能
- 完整四模块场景（排查 → 取证 → 加固 → 报告）
- 分支剧情系统（失败 → 危机处理 → 报告）
- LLM 驱动的 NPC 对话
- 安全报告自动生成
- 用户认证系统

### 第三阶段：增强
- 多人同时训练（排行榜/分组）
- 自定义场景编辑器
- 更多场景模板
- 训练回放分析
- CI/CD 集成

---

## License

MIT