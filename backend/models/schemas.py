"""Pydantic models for API request/response schemas."""

from pydantic import BaseModel, Field
from typing import Optional, Literal


class ChatRequest(BaseModel):
    message: str = Field(..., description="用户输入消息")
    session_id: Optional[str] = Field(default=None, description="会话ID")


class ChatResponse(BaseModel):
    session_id: str
    reply: str
    agent_type: Optional[str] = None


class PlanRequest(BaseModel):
    subject: str = Field(..., description="学科名称")
    goal: str = Field(..., description="学习目标")
    duration_weeks: int = Field(default=4, ge=1, le=52, description="计划时长(周)")


class PlanResponse(BaseModel):
    plan: str
    milestones: list[str]


class CodeRequest(BaseModel):
    code: str = Field(..., description="源代码")
    language: str = Field(default="python", description="编程语言")
    task: Literal["explain", "debug", "optimize", "generate"] = Field(
        default="explain", description="任务类型"
    )
    question: Optional[str] = Field(default=None, description="附加问题")


class CodeResponse(BaseModel):
    result: str


class UploadResponse(BaseModel):
    filename: str
    message: str
    chunks: int = 0
