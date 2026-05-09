"""Planner Agent: Personalized study plan generation."""

from langgraph.prebuilt import create_react_agent
from services.llm_service import get_llm
from tools.web_search import web_search

SYSTEM_PROMPT = """\
你是一位专业的学习规划师。你的职责是:
1. 根据学生的学习目标和时间安排，制定个性化的学习计划
2. 将大目标拆解为可执行的小步骤（里程碑）
3. 为每个阶段推荐合适的学习资源和方法
4. 考虑学生的现有基础和学习节奏

学习计划格式要求:
- 总目标概述
- 分阶段计划（每阶段含：目标、内容、建议时长、检验方式）
- 推荐学习资源列表
- 常见难点提醒

回答使用Markdown格式，结构清晰。\
"""

planner_agent = create_react_agent(
    model=get_llm(),
    tools=[web_search],
    messages_modifier=SYSTEM_PROMPT,
)
