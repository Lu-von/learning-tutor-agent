"""Supervisor Router: LangGraph-based multi-agent orchestration.

Uses a StateGraph to classify user intent and route to one of four
specialized agents: tutor, code, planner, or knowledge.
"""

from typing import Literal, Annotated
from typing_extensions import TypedDict

from langgraph.graph import StateGraph, END
from langgraph.graph.message import add_messages
from langchain_core.messages import HumanMessage, AIMessage, BaseMessage
from langchain_core.prompts import ChatPromptTemplate

from services.llm_service import get_llm
from agents.tutor_agent import tutor_agent
from agents.code_agent import code_agent
from agents.planner_agent import planner_agent
from agents.knowledge_agent import knowledge_agent

# ── State ────────────────────────────────────────────────────────────

class SupervisorState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]
    next_agent: str
    session_id: str


# ── Router prompt ─────────────────────────────────────────────────────

ROUTER_PROMPT = ChatPromptTemplate.from_messages([
    ("system", """\
你是一个智能路由助手，负责将用户的问题分类到最合适的专业Agent处理。

可用的Agent类型:
- "tutor" : 学科知识辅导（数学、物理、计算机科学、语言学习等概念解释、例题讲解）
- "code"  : 编程相关问题（代码分析、调试、优化、代码生成、算法问题）
- "planner": 学习计划制定（需要规划学习路线、制定复习计划、考试准备计划等）
- "knowledge": 知识库检索（查询已上传的学习资料、文档内容、教材相关问题）

请仔细分析用户输入，只输出一个词来表示最合适的Agent类型（tutor/code/planner/knowledge），不要输出其他内容。\
"""),
    ("human", "用户输入: {input}"),
])


# ── Router function ────────────────────────────────────────────────────

def classify_intent(state: SupervisorState) -> SupervisorState:
    """Classify user intent and set the next_agent field."""
    messages = state["messages"]
    last_human = ""
    for m in reversed(messages):
        if isinstance(m, HumanMessage):
            last_human = m.content
            break

    if isinstance(last_human, list):
        last_human = str(last_human)

    # Quick keyword-based pre-routing for faster response
    lower = last_human.lower()

    code_keywords = ["代码", "code", "bug", "debug", "报错", "error", "函数",
                     "function", "算法", "algorithm", "编程", "programming",
                     "python", "java", "c++", "javascript", "优化", "optimize",
                     "怎么实现", "写一个", "帮我写"]
    if any(kw in lower for kw in code_keywords):
        return {**state, "next_agent": "code"}

    plan_keywords = ["计划", "plan", "学习路线", "规划", "schedule", "复习安排",
                     "考试准备", "备考", "时间安排", "如何学习", "怎么学"]
    if any(kw in lower for kw in plan_keywords):
        return {**state, "next_agent": "planner"}

    knowledge_keywords = ["资料", "文档", "教材", "课件", "上传", "file", "pdf",
                          "知识库", "检索", "查找资料", "文档内容", "笔记"]
    if any(kw in lower for kw in knowledge_keywords):
        return {**state, "next_agent": "knowledge"}

    # Default: use LLM for nuanced classification
    try:
        llm = get_llm(temperature=0.0)
        chain = ROUTER_PROMPT | llm
        result = chain.invoke({"input": last_human})
        agent_type = str(result.content).strip().lower().rstrip(".")
        if agent_type not in ("tutor", "code", "planner", "knowledge"):
            agent_type = "tutor"
    except Exception:
        agent_type = "tutor"

    return {**state, "next_agent": agent_type}


# ── Agent node wrappers ────────────────────────────────────────────────

def validate_and_truncate(documents, max_size: int = 50000) -> list:
    """Safety filter: truncate documents to prevent excessive token usage."""
    result = []
    for doc in documents:
        # compress images
        if hasattr(doc, "page_content") and len(doc.page_content) > max_size:
            doc.page_content = doc.page_content[:max_size]
        result.append(doc)
    return result


async def tutor_node(state: SupervisorState) -> SupervisorState:
    messages = validate_and_truncate(state["messages"])
    result = await tutor_agent.ainvoke({"messages": messages})
    return {
        "messages": [AIMessage(content=str(result["messages"][-1].content))],
        "next_agent": "tutor"
    }


async def code_node(state: SupervisorState) -> SupervisorState:
    messages = validate_and_truncate(state["messages"])
    result = await code_agent.ainvoke({"messages": messages})
    return {
        "messages": [AIMessage(content=str(result["messages"][-1].content))],
        "next_agent": "code"
    }


async def planner_node(state: SupervisorState) -> SupervisorState:
    messages = validate_and_truncate(state["messages"])
    result = await planner_agent.ainvoke({"messages": messages})
    return {
        "messages": [AIMessage(content=str(result["messages"][-1].content))],
        "next_agent": "planner"
    }


async def knowledge_node(state: SupervisorState) -> SupervisorState:
    messages = validate_and_truncate(state["messages"])
    result = await knowledge_agent.ainvoke({"messages": messages})
    return {
        "messages": [AIMessage(content=str(result["messages"][-1].content))],
        "next_agent": "knowledge"
    }


# ── Route function ────────────────────────────────────────────────────

def route_to_agent(state: SupervisorState) -> Literal["tutor", "code", "planner", "knowledge"]:
    return state["next_agent"]


# ── Build the graph ───────────────────────────────────────────────────

def build_supervisor_graph() -> StateGraph:
    """Construct the LangGraph StateGraph for multi-agent supervision."""
    workflow = StateGraph(SupervisorState)

    # Add nodes
    workflow.add_node("classify", classify_intent)
    workflow.add_node("tutor", tutor_node)
    workflow.add_node("code", code_node)
    workflow.add_node("planner", planner_node)
    workflow.add_node("knowledge", knowledge_node)

    # Edges
    workflow.set_entry_point("classify")
    workflow.add_conditional_edges(
        "classify",
        route_to_agent,
        {
            "tutor": "tutor",
            "code": "code",
            "planner": "planner",
            "knowledge": "knowledge",
        }
    )
    workflow.add_edge("tutor", END)
    workflow.add_edge("code", END)
    workflow.add_edge("planner", END)
    workflow.add_edge("knowledge", END)

    return workflow.compile()


# Singleton instance
supervisor_graph = build_supervisor_graph()
