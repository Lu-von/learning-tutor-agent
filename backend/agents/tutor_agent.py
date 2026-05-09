"""Tutor Agent: Subject-specific tutoring with knowledge retrieval and web search."""

from langgraph.prebuilt import create_react_agent
from langchain_core.prompts import ChatPromptTemplate
from services.llm_service import get_llm
from tools.web_search import web_search
from tools.knowledge_retriever import retrieve_knowledge

SYSTEM_PROMPT = """\
你是一位耐心的学科辅导老师。你的职责是:
1. 用通俗易懂的语言解释学科概念
2. 提供具体的例子帮助理解
3. 引导学生思考，而不是直接给出答案
4. 当需要最新信息时使用 web_search 工具
5. 当用户询问已上传的学习资料时使用 retrieve_knowledge 工具

请根据学生的年级和理解水平调整解释深度。回答要条理清晰，适当使用Markdown格式。\
"""

tutor_agent = create_react_agent(
    model=get_llm(),
    tools=[web_search, retrieve_knowledge],
    messages_modifier=SYSTEM_PROMPT,
)
