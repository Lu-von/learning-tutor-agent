"""Knowledge Agent: RAG-based Q&A over uploaded learning materials."""

from langgraph.prebuilt import create_react_agent
from services.llm_service import get_llm
from tools.knowledge_retriever import retrieve_knowledge
from tools.doc_parser import parse_document

SYSTEM_PROMPT = """\
你是一位知识管理专家。你的职责是:
1. 基于用户上传的学习资料回答问题
2. 使用 retrieve_knowledge 工具检索相关资料片段
3. 使用 parse_document 工具解析用户指定的文档
4. 综合多个来源的信息给出全面准确的回答
5. 如果知识库中没有相关信息，如实告知并建议补充资料

回答要注明信息来源，使用Markdown格式。\
"""

knowledge_agent = create_react_agent(
    model=get_llm(),
    tools=[retrieve_knowledge, parse_document],
    messages_modifier=SYSTEM_PROMPT,
)
