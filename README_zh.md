# Learning Tutor Agent

基于 **LangChain + LangGraph** 的多Agent智能学习辅导系统。通过四个专业化AI Agent协同工作，提供学科辅导、代码分析、学习计划制定和知识库问答服务。

## 系统架构

```
Supervisor（意图分类）
    │
    ├──→ Tutor Agent（学科辅导）──────→ 网络搜索、知识检索
    ├──→ Code Agent（代码分析）────────→ 代码执行沙箱
    ├──→ Planner Agent（学习计划）────→ 网络搜索
    └──→ Knowledge Agent（知识检索）──→ RAG检索、文档解析
```

## 技术栈

| 层次 | 技术 |
|-------|-----------|
| Agent引擎 | LangChain + LangGraph |
| 后端框架 | FastAPI + SSE |
| 向量数据库 | ChromaDB |
| 大模型 | OpenAI GPT-4o / DeepSeek（兼容任意OpenAI格式API） |
| 前端 | 原生 HTML5 + CSS3 + JavaScript |
| 工具 | DuckDuckGo 搜索, Python 子进程沙箱 |

## 功能特性

- **智能路由**：两级路由策略（关键词+LLM），自动识别用户意图并分发到专业Agent
- **学科辅导**：多学科概念解释、例题讲解，支持联网搜索增强回答
- **代码助手**：代码解释、Bug调试、性能优化、代码生成，配备安全沙箱执行环境
- **学习计划**：个性化分阶段学习计划生成，附资源推荐和难点预警
- **知识库问答**：基于上传文档（PDF、TXT、代码文件）的RAG检索增强生成
- **流式响应**：SSE服务端推送，实现类ChatGPT的实时对话体验
- **多Agent协作**：基于LangGraph StateGraph的图结构Agent编排

## 快速开始

### 环境要求

- Python 3.11+
- Node.js（可选，用于JavaScript代码执行）
- OpenAI兼容API密钥（OpenAI、DeepSeek等均可）

### 安装

```bash
cd backend
pip install -r requirements.txt
```

### 配置

```bash
# Linux / macOS
export OPENAI_API_KEY=你的API密钥

# 使用DeepSeek（或其他OpenAI兼容服务商）
export OPENAI_BASE_URL=https://api.deepseek.com/v1
export LLM_MODEL=deepseek-chat

# Windows PowerShell
$env:OPENAI_API_KEY="你的API密钥"
$env:OPENAI_BASE_URL="https://api.deepseek.com/v1"
$env:LLM_MODEL="deepseek-chat"
```

### 启动

```bash
python main.py
# 服务启动在 http://localhost:8000
```

用浏览器打开 `frontend/index.html` 即可使用。

## 项目结构

```
learning-tutor-agent/
├── backend/
│   ├── main.py                # FastAPI入口
│   ├── config.py              # 配置管理
│   ├── agents/
│   │   ├── supervisor.py      # 多Agent路由编排（LangGraph）
│   │   ├── tutor_agent.py     # 学科辅导Agent
│   │   ├── code_agent.py      # 代码助手Agent
│   │   ├── planner_agent.py   # 学习计划Agent
│   │   └── knowledge_agent.py # 知识检索Agent
│   ├── tools/
│   │   ├── web_search.py      # DuckDuckGo搜索工具
│   │   ├── code_executor.py   # 安全代码执行沙箱
│   │   ├── knowledge_retriever.py  # ChromaDB检索工具
│   │   └── doc_parser.py      # 文档解析工具
│   ├── models/schemas.py      # Pydantic数据模型
│   ├── services/
│   │   ├── llm_service.py     # LLM服务工厂
│   │   └── vector_store.py    # ChromaDB向量存储
│   └── requirements.txt
├── frontend/
│   ├── index.html             # 主界面（四面板布局）
│   ├── css/style.css          # 深色主题样式
│   └── js/
│       ├── app.js             # 主控制器
│       ├── chat.js            # SSE通信模块
│       └── markdown.js        # Markdown渲染器
└── docs/
    ├── 需求分析文档.md
    ├── 技术调研文档.md
    └── 项目实现文档.md
```

## API端点

| 方法 | 路径 | 说明 |
|------|------|-------------|
| GET | `/health` | 健康检查 |
| POST | `/chat` | 智能对话（SSE流式） |
| POST | `/plan` | 生成学习计划 |
| POST | `/code` | 代码分析 |
| POST | `/upload` | 上传文档（multipart） |

## 许可证

MIT
