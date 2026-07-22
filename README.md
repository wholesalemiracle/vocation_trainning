# 智慧商务AI助手平台

基于 Python 全栈技术架构的企业级 AI 应用，Vue3 + FastAPI + LangChain/LangGraph + DashScope（阿里云百炼）。

## 环境要求

| 环境 | 版本要求 | 说明 |
|---|---|---|
| Python | **3.10+**（开发使用 3.13） | 3.9 以下不兼容 chromadb/langchain |
| Node.js | **18+** | 前端构建 |
| npm | 9+ | 随 Node.js 自带 |
| pip | 23+ | Python 包管理 |
| 操作系统 | Windows / macOS / Linux | 无特殊要求 |

## 快速启动

### 第一步：克隆项目

```bash
git clone <repo-url>
cd vocation_project
```

### 第二步：配置 API Key

编辑 `backend/config.py`，将 `DASHSCOPE_API_KEY` 替换为你的阿里云百炼 API Key：

```python
DASHSCOPE_API_KEY = "sk-xxxxxxxxxxxxxxxx"
```

> 获取地址：https://bailian.console.aliyun.com/ → API-KEY 管理。不填 Key 可以跑基础 CRUD 和登录，但 AI 对话和知识库功能无法使用。

### 第三步：启动后端

```bash
# 1. 创建虚拟环境
python -m venv .venv

# 2. 激活虚拟环境
#    Windows:
.venv\Scripts\activate
#    macOS / Linux:
source .venv/bin/activate

# 3. 安装 Python 依赖
pip install -r requirements.txt

# 4. 启动（三选一）
python main.py
# 或
python -m uvicorn main:app --host 127.0.0.1 --port 8000
# 或 .venv\Scripts\python.exe main.py
```

启动成功后会打印：
```
导入： ai_chat
✅ 已注册路由: ai_chat
导入： auth
✅ 已注册路由: auth
...
INFO:     Application startup complete.
INFO:     Uvicorn running on http://127.0.0.1:8000
```

后端地址：
- API 服务：http://localhost:8000
- Swagger 文档：http://localhost:8000/docs
- 健康检查：http://localhost:8000/health

### 第四步：启动前端

```bash
cd frontend
npm install
npm run dev
```

前端地址：http://localhost:5173

### 第五步：登录

启动时数据库自动创建表并插入种子数据：

| 角色 | 用户名 | 密码 |
|---|---|---|
| 管理员 | admin | 123456 |

也可在登录页点击「去注册」自行创建账号。

---

## Python 依赖清单

完整列表见 `requirements.txt`，核心包如下：

| 包名 | 版本 | 用途 |
|---|---|---|
| fastapi | 0.139+ | Web 框架 |
| uvicorn | 0.51+ | ASGI 服务器 |
| pydantic | 2.13+ | 数据校验 |
| sqlalchemy | 2.0+ | ORM 数据库操作 |
| passlib | 1.7+ | 密码哈希（bcrypt 4.0.1） |
| python-jose | 3.5+ | JWT Token 签发与校验 |
| dashscope | 1.26+ | 阿里云百炼 SDK |
| langchain | 1.3+ | LLM 应用框架 |
| langchain-community | 0.4+ | 社区扩展（ChatTongyi/DashScopeEmbedding） |
| langchain-chroma | 1.1+ | Chroma 向量库集成 |
| langchain-text-splitters | 1.1+ | 文档分段 |
| langgraph | 1.2+ | Agent 状态图编排 |
| langgraph-prebuilt | 1.1+ | ReAct Agent 预置 |
| chromadb | 1.5+ | 向量数据库 |
| pypdf | 5+ | PDF 解析（PyPDFLoader 依赖） |
| docx2txt | 0.8+ | Word 文档解析（Docx2txtLoader 依赖） |
| python-multipart | 0.0+ | 文件上传支持 |

### 安装常见问题

```bash
# bcrypt 版本冲突（若 passlib 报 _bcrypt.__about__ 错误）
pip install bcrypt==4.0.1

# pypdf 或 docx2txt 缺失（上传 PDF/Word 报错）
pip install pypdf docx2txt
```

## 前端依赖清单

| 包名 | 版本 | 用途 |
|---|---|---|
| vue | ^3.5 | 前端框架 |
| vite | ^8.1 | 构建工具 |
| @vitejs/plugin-vue | ^6.0 | Vite Vue 插件 |
| vue-router | ^5.2 | 前端路由 |
| pinia | ^4.0 | 状态管理 |
| axios | ^1.18 | HTTP 请求 |

---

## 项目结构

```
vocation_project/
├── main.py                       # FastAPI 入口，启动时自动建表+注册路由
├── schemas.py                    # Pydantic 请求/响应模型
├── requirements.txt              # Python 完整依赖（pip freeze）
│
├── backend/
│   ├── config.py                 # ⚠️ DashScope 配置（API Key + 模型选择）
│   ├── database.py               # SQLAlchemy 引擎、会话工厂、get_db 依赖
│   ├── models.py                 # 4张表：User / BusinessData / Conversation / ChatMessage
│   ├── init_db.py                # 手动初始化数据库脚本（可选）
│   ├── services/
│   │   ├── llm_service.py        # DashScope LLM（chat / chat_stream / get_langchain_chat_model）
│   │   ├── rag_service.py        # RAG（ingest / retrieve / delete / list）
│   │   └── agent_service.py      # LangGraph Agent（4个工具 + 流式/非流式）
│   └── prompts/
│       └── templates.py          # 3套提示词：客服助手 / 知识库问答 / 分析报告
│
├── routers/
│   ├── auth.py                   # 注册/登录/JWT 校验
│   ├── business_class.py         # 商务数据 CRUD（已接入 ORM）
│   ├── ai_chat.py                # AI 对话（默认走 Agent，自动调工具）
│   └── knowledge.py              # 知识库上传/列表/删除/检索
│
└── frontend/
    ├── index.html
    ├── package.json
    ├── vite.config.js
    └── src/
        ├── main.js               # 入口：挂载 Pinia + Router
        ├── App.vue               # 根组件：router-view
        ├── style.css             # 全局样式
        ├── router/index.js       # 路由配置 + 守卫
        ├── stores/user.js        # Pinia：用户登录态 + token 持久化
        ├── api/
        │   ├── request.js        # Axios 实例（baseURL/token 注入/401 清除）
        │   ├── auth.js           # 登录/注册/获取用户 API
        │   ├── business.js       # 商务数据 CRUD API
        │   ├── chat.js           # AI 对话 API（含 SSE fetch）
        │   └── knowledge.js      # 知识库 API（含文件上传 fetch）
        ├── views/
        │   ├── Login.vue         # 登录/注册页
        │   ├── Home.vue          # 布局组件（导航栏 + router-view）
        │   ├── ChatView.vue      # AI 对话页（流式+对话历史）
        │   └── KnowledgeView.vue # 知识库管理页（拖拽上传+检索）
        └── components/
            └── BusinessList.vue  # 商务数据 CRUD 页
```

### 关键设计决策

1. **路由自动注册**：`main.py` 扫描 `routers/` 目录，任何导出 `router` 对象的文件自动注册。新增接口只需在该目录加文件。
2. **所有对话都走 Agent**：不管选什么提示词，LLM 都带工具。Agent 的 system prompt 由 `templates.py` 的角色提示词 + 工具说明动态拼接。
3. **owner_id 自动绑定**：创建商务数据时从 JWT 解析当前用户 ID，前端不传、不可改。
4. **数据库启动自动建表**：`@app.on_event("startup")` 调用 `Base.metadata.create_all()`，空库自动插入种子数据。
5. **流式 SSE**：前端用 `fetch` + `ReadableStream` 读取，后端 `StreamingResponse(generate(), media_type="text/event-stream")` 输出。

---

## 技术栈总览

| 层 | 技术 | 说明 |
|---|---|---|
| 前端框架 | Vue 3 + Vite | 组件化 SPA |
| 前端状态 | Pinia | 用户登录态管理 |
| 前端路由 | Vue Router 5 | Hash 模式，路由守卫 |
| 前端 HTTP | Axios + fetch | Axios 普通请求，fetch 用于 SSE 流 |
| 后端框架 | FastAPI | 自动生成 OpenAPI 文档 |
| 后端 ORM | SQLAlchemy 2.0 | 4 张业务表 |
| 数据校验 | Pydantic 2 | 请求/响应模型校验 |
| 数据库 | SQLite | 文件型数据库，可换 PostgreSQL |
| 认证 | JWT (python-jose) + bcrypt | Token 24h 有效 |
| AI 模型 | 通义千问 qwen-plus | 阿里云百炼 DashScope |
| AI 框架 | LangChain + LangGraph | Agent 编排 + RAG |
| 向量模型 | text-embedding-v3 | 阿里云百炼 DashScope |
| 向量库 | Chroma | 本地持久化 |

---

## 功能完成情况

### ✅ 已完成模块

| 编号 | 模块 | 核心文件 | 功能点 |
|---|---|---|---|
| 1 | 用户认证 | `routers/auth.py`、`Login.vue` | 注册/登录/登出、JWT 签发/校验、路由守卫、token localStorage 持久化 |
| 2 | 商务数据 CRUD | `routers/business_class.py`、`BusinessList.vue` | 增删改查、搜索筛选、owner_id 自动绑定、列表分状态过滤 |
| 3 | AI 对话 | `routers/ai_chat.py`、`ChatView.vue` | 流式 SSE 输出、3 种提示词风格切换、多轮对话上下文、对话历史侧边栏 |
| 4 | Agent 工具调用 | `backend/services/agent_service.py` | LangGraph ReAct Agent、数据库查询（按所有者/关键词/全部）、知识库检索、用户无感自动调用 |
| 5 | RAG 知识库 | `backend/services/rag_service.py`、`routers/knowledge.py`、`KnowledgeView.vue` | 文档上传（txt/pdf/docx/md）、自动分段、向量存储、相似度检索、删除 |
| 6 | 前端框架 | `frontend/src/` | Vue Router 多页面、Pinia 状态管理、Axios 封装、响应式布局 |

### ⚠️ 建议后续完成

按实训考核方案（暨南大学 2023 级实训方案 3），以下为待完成模块：

| 优先级 | 模块 | 对应评分项 | 技术要点 |
|---|---|---|---|
| ★★★ | **可视化大屏** | 功能完整性（决策者端） | ECharts：咨询量统计、问题分类饼图、满意度趋势、AI 洞察卡片；新增路由 `/dashboard` |
| ★★★ | **多角色页面拆分** | 功能完整性（4 个用户端） | 企业用户端（ChatView + KnowledgeView）、客服端（AI 回复推荐 + 记录管理）、管理员端（用户管理 + AI 配置）、决策者端（大屏） |
| ★★☆ | **管理员后台** | 功能完整性 | 用户列表管理（启用/禁用）、提示词模板编辑页、AI 对话记录查看与分析、模型参数配置 |
| ★★☆ | **Docker 部署** | 全栈开发部署能力 | 前后端 Dockerfile、Docker Compose 编排（FastAPI + Vue3 + Redis） |
| ★★☆ | **项目文档** | 需求分析与架构设计 | 需求规格说明书、系统架构图（含 AI 服务编排）、答辩 PPT |
| ★☆☆ | **Dify 集成** | AI 智能体开发 | Docker 部署 Dify、搭建知识库工作流、文字转语音工具 |
| ★☆☆ | **token 窗口管理** | 运行稳定性 | 对话超 13 万 tokens 时自动截断或压缩历史 |
| ★☆☆ | **数据导出** | 加分项 | 商务数据导出 Excel、AI 分析报告导出 PDF |

---

## API 接口一览

### 认证

| 方法 | 路径 | 说明 | 需 Token |
|---|---|---|---|
| POST | `/auth/register` | 用户注册 | 否 |
| POST | `/auth/login` | 用户登录，返回 JWT | 否 |
| GET | `/auth/me` | 获取当前登录用户信息 | 是 |

### 商务数据

| 方法 | 路径 | 说明 | 需 Token |
|---|---|---|---|
| GET | `/business/` | 列表（支持 `?status=draft&search=xxx`） | 否 |
| GET | `/business/{id}` | 详情 | 否 |
| POST | `/business/` | 创建（owner_id 自动取自 Token） | 是 |
| PUT | `/business/{id}` | 更新（部分字段） | 是 |
| DELETE | `/business/{id}` | 删除 | 是 |

### AI 对话

| 方法 | 路径 | 说明 | 需 Token |
|---|---|---|---|
| GET | `/ai/prompts` | 可用提示词模板列表 | 否 |
| POST | `/ai/chat` | 对话（JSON 返回完整回复） | 是 |
| POST | `/ai/chat/stream` | 对话（SSE 流式输出） | 是 |
| GET | `/ai/conversations` | 当前用户对话列表 | 是 |
| GET | `/ai/conversations/{id}` | 某对话的消息记录 | 是 |

流式请求格式：
```json
{
  "prompt_key": "customer_service",
  "message": "帮我查一下所有者ID为1的商务数据",
  "conversation_id": null
}
```

### 知识库

| 方法 | 路径 | 说明 | 需 Token |
|---|---|---|---|
| POST | `/knowledge/upload` | 上传文档（form-data） | 是 |
| GET | `/knowledge/list` | 已上传文档列表 | 是 |
| DELETE | `/knowledge/{doc_id}` | 删除文档（向量+文件） | 是 |
| POST | `/knowledge/search` | 检索测试 `{"query":"xxx","top_k":5}` | 是 |

---

## ⚠️ 注意事项

1. **API Key 安全**：`backend/config.py` 中的 `DASHSCOPE_API_KEY` 不要提交到公开仓库。建议 `.gitignore` 中排除该文件或使用环境变量。
2. **生成文件排除**：以下目录/文件为运行时生成，应加入 `.gitignore`：
   - `abc_business.db`（SQLite 数据库）
   - `chroma_db/`（向量数据库）
   - `uploads/`（上传的文档）
   - `.venv/`（Python 虚拟环境）
   - `node_modules/`（前端依赖）
   - `frontend/dist/`（前端构建产物）
3. **Python 版本**：项目依赖 langchain、chromadb 等包，要求 Python 3.10+。如果系统默认 Python 版本较低，请确保创建虚拟环境时使用 3.10+ 的 Python。
4. **跨域配置**：后端 `main.py` 已配置 CORS 允许 `localhost:5173`。如果前端端口改变，需要同步修改。
