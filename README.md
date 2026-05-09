# Learning Tutor Agent

A multi-agent intelligent tutoring system built with **LangChain + LangGraph**, powered by LLMs. It features four specialized AI agents working together to provide subject tutoring, code analysis, study planning, and knowledge-based Q&A.

## Architecture

```
Supervisor (Intent Classification)
    │
    ├──→ Tutor Agent ──────────→ Web Search, Knowledge Retrieval
    ├──→ Code Agent ───────────→ Code Execution Sandbox
    ├──→ Planner Agent ────────→ Web Search
    └──→ Knowledge Agent ──────→ RAG Retrieval, Document Parsing
```

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Agent Engine | LangChain + LangGraph |
| Backend | FastAPI + SSE |
| Vector DB | ChromaDB |
| LLM | OpenAI GPT-4o / DeepSeek (or any OpenAI-compatible API) |
| Frontend | Vanilla HTML5 + CSS3 + JavaScript |
| Tools | DuckDuckGo Search, Python Subprocess Sandbox |

## Features

- **Intelligent Routing**: Two-tier routing (keyword + LLM) to automatically dispatch user intent to specialized agents
- **Subject Tutoring**: Multi-discipline concept explanations with examples, enhanced by live web search
- **Code Assistant**: Code explanation, bug debugging, performance optimization, code generation, with a safe sandbox execution environment
- **Study Planner**: Personalized multi-phase study plans with resource recommendations
- **Knowledge Base Q&A**: RAG (Retrieval-Augmented Generation) over uploaded documents (PDF, TXT, code files)
- **Streaming Responses**: SSE-based server push for real-time chat experience
- **Multi-Agent Collaboration**: Graph-based agent orchestration via LangGraph StateGraph

## Quick Start

### Prerequisites

- Python 3.11+
- Node.js (optional, for JavaScript code execution)
- An OpenAI-compatible API key (OpenAI, DeepSeek, etc.)

### Setup

```bash
# Clone and enter backend
cd backend
pip install -r requirements.txt
```

### Configuration

```bash
# Linux / macOS
export OPENAI_API_KEY=your-api-key

# Or use DeepSeek (or any OpenAI-compatible provider)
export OPENAI_BASE_URL=https://api.deepseek.com/v1
export LLM_MODEL=deepseek-chat

# Windows PowerShell
$env:OPENAI_API_KEY="your-api-key"
$env:OPENAI_BASE_URL="https://api.deepseek.com/v1"
$env:LLM_MODEL="deepseek-chat"
```

### Run

```bash
python main.py
# Server starts at http://localhost:8000
```

Open `frontend/index.html` in your browser.

## Project Structure

```
learning-tutor-agent/
├── backend/
│   ├── main.py                # FastAPI entry point
│   ├── config.py              # Configuration management
│   ├── agents/
│   │   ├── supervisor.py      # Multi-agent router (LangGraph)
│   │   ├── tutor_agent.py     # Subject tutoring agent
│   │   ├── code_agent.py      # Code assistant agent
│   │   ├── planner_agent.py   # Study planner agent
│   │   └── knowledge_agent.py # RAG knowledge agent
│   ├── tools/
│   │   ├── web_search.py      # DuckDuckGo search tool
│   │   ├── code_executor.py   # Safe code execution sandbox
│   │   ├── knowledge_retriever.py  # ChromaDB retrieval tool
│   │   └── doc_parser.py      # Document parsing tool
│   ├── models/schemas.py      # Pydantic data models
│   ├── services/
│   │   ├── llm_service.py     # LLM service factory
│   │   └── vector_store.py    # ChromaDB vector store
│   └── requirements.txt
├── frontend/
│   ├── index.html             # Main UI (4 panels)
│   ├── css/style.css          # Dark theme styles
│   └── js/
│       ├── app.js             # Main controller
│       ├── chat.js            # SSE communication module
│       └── markdown.js        # Markdown renderer
└── docs/
    ├── 需求分析文档.md
    ├── 技术调研文档.md
    └── 项目实现文档.md
```

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/health` | Health check |
| POST | `/chat` | Chat with SSE streaming |
| POST | `/plan` | Generate study plan |
| POST | `/code` | Analyze code |
| POST | `/upload` | Upload document (multipart) |

## License

MIT
