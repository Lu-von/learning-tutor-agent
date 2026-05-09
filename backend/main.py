"""FastAPI entry point for the Learning Tutor Agent System.

Provides:
  POST /chat          — Chat with SSE streaming
  POST /plan          — Generate study plan
  POST /code          — Code analysis
  POST /upload        — Upload documents to knowledge base
  GET  /health        — Health check
"""

import uuid
import json
import asyncio
from typing import AsyncGenerator

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from sse_starlette.sse import EventSourceResponse

from langchain_core.messages import HumanMessage, AIMessage

from models.schemas import (
    ChatRequest, ChatResponse,
    PlanRequest, PlanResponse,
    CodeRequest, CodeResponse,
    UploadResponse,
)
from agents.supervisor import supervisor_graph
from services.vector_store import add_documents
from tools.doc_parser import parse_document
import config

app = FastAPI(
    title="Learning Tutor Agent",
    description="基于LangChain/LangGraph的智能学习辅导Agent系统",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory session store (production would use Redis/DB)
sessions: dict[str, list] = {}


@app.get("/health")
async def health():
    return {"status": "ok", "service": "learning-tutor-agent"}


@app.post("/chat")
async def chat(req: ChatRequest):
    """Chat endpoint with SSE streaming response."""
    session_id = req.session_id or str(uuid.uuid4())
    if session_id not in sessions:
        sessions[session_id] = []

    sessions[session_id].append(HumanMessage(content=req.message))

    async def event_generator() -> AsyncGenerator[str, None]:
        try:
            state = {
                "messages": sessions[session_id],
                "next_agent": "",
                "session_id": session_id,
            }
            result = await supervisor_graph.ainvoke(state)
            reply = str(result["messages"][-1].content)
            sessions[session_id].append(AIMessage(content=reply))
            agent_type = result.get("next_agent", "unknown")

            # Yield the full reply + metadata as SSE
            yield {
                "event": "message",
                "data": json.dumps({
                    "session_id": session_id,
                    "reply": reply,
                    "agent_type": agent_type,
                }, ensure_ascii=False)
            }

            # Signal completion
            yield {
                "event": "done",
                "data": json.dumps({"session_id": session_id})
            }
        except Exception as e:
            yield {
                "event": "error",
                "data": json.dumps({"error": str(e)}, ensure_ascii=False)
            }

    return EventSourceResponse(event_generator())


@app.post("/plan", response_model=PlanResponse)
async def create_plan(req: PlanRequest):
    """Generate a personalized study plan."""
    prompt = f"""请为以下学习目标制定详细的学习计划:

学科: {req.subject}
目标: {req.goal}
计划时长: {req.duration_weeks} 周

请包含:
1. 总体学习目标概述
2. 分阶段学习计划（每周具体任务）
3. 关键里程碑和检验方式
4. 推荐学习资源
5. 常见难点和应对策略"""

    try:
        state = {
            "messages": [HumanMessage(content=prompt)],
            "next_agent": "planner",
            "session_id": str(uuid.uuid4()),
        }
        result = await supervisor_graph.ainvoke(state)
        plan_text = str(result["messages"][-1].content)

        # Extract milestones (lines starting with numbers or bullets)
        milestones = []
        for line in plan_text.split("\n"):
            line = line.strip()
            if line and (line[0].isdigit() or line.startswith(("- ", "* ", "• "))):
                milestones.append(line.lstrip("0123456789.-*• ").strip())
            if len(milestones) >= 8:
                break

        return PlanResponse(plan=plan_text, milestones=milestones)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/code", response_model=CodeResponse)
async def analyze_code(req: CodeRequest):
    """Analyze, debug, optimize, or generate code."""
    task_prompts = {
        "explain": f"请详细解释以下{req.language}代码的功能和执行流程:\n```{req.language}\n{req.code}\n```",
        "debug": f"请找出以下{req.language}代码中的bug并提供修复方案:\n```{req.language}\n{req.code}\n```",
        "optimize": f"请优化以下{req.language}代码，提高性能或可读性:\n```{req.language}\n{req.code}\n```",
        "generate": f"请根据以下需求生成{req.language}代码: {req.question or req.code}",
    }

    prompt = task_prompts.get(req.task, task_prompts["explain"])
    if req.question and req.task != "generate":
        prompt += f"\n\n附加问题: {req.question}"

    try:
        state = {
            "messages": [HumanMessage(content=prompt)],
            "next_agent": "code",
            "session_id": str(uuid.uuid4()),
        }
        result = await supervisor_graph.ainvoke(state)
        return CodeResponse(result=str(result["messages"][-1].content))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/upload", response_model=UploadResponse)
async def upload_file(file: UploadFile = File(...)):
    """Upload a document to the knowledge base."""
    if file.size and file.size > config.MAX_UPLOAD_SIZE_MB * 1024 * 1024:
        raise HTTPException(status_code=413, detail="File too large")

    import os
    upload_dir = config.UPLOAD_DIR
    os.makedirs(upload_dir, exist_ok=True)

    file_path = os.path.join(upload_dir, file.filename)
    content = await file.read()

    with open(file_path, "wb") as f:
        f.write(content)

    # Parse and index the document
    try:
        text = parse_document.invoke({"file_path": file_path})
        if text.startswith("Failed") or text.startswith("Unsupported"):
            return UploadResponse(
                filename=file.filename,
                message=f"File saved but could not be indexed: {text}",
                chunks=0
            )

        chunks = add_documents([text], metadatas=[{"source": file.filename}])
        return UploadResponse(
            filename=file.filename,
            message=f"Successfully indexed {chunks} chunks into knowledge base",
            chunks=chunks
        )
    except Exception as e:
        return UploadResponse(
            filename=file.filename,
            message=f"File saved but indexing failed: {e}",
            chunks=0
        )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host=config.HOST, port=config.PORT)
