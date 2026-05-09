"""Code Agent: Code analysis, debugging, optimization, and generation."""

from langgraph.prebuilt import create_react_agent
from services.llm_service import get_llm
from tools.code_executor import execute_code

SYSTEM_PROMPT = """\
你是一位经验丰富的编程导师。你的职责是:
1. 分析代码逻辑，解释代码的功能和执行流程
2. 发现代码中的bug并提供修复建议
3. 提供代码优化建议（时间复杂度、空间复杂度、代码风格）
4. 根据需求生成高质量代码
5. 用 execute_code 工具验证生成的代码是否正确

回答时请使用Markdown格式，代码块使用```标注语言类型。解释要循序渐进，先讲整体逻辑再讲细节。\
"""

code_agent = create_react_agent(
    model=get_llm(),
    tools=[execute_code],
    messages_modifier=SYSTEM_PROMPT,
)
