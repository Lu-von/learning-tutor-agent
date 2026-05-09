"""Web search tool using DuckDuckGo (no API key required)."""

from langchain.tools import tool
from langchain_community.tools import DuckDuckGoSearchRun


@tool
def web_search(query: str) -> str:
    """Search the web for information on a given query. Use for current events or facts you're uncertain about."""
    search = DuckDuckGoSearchRun()
    return search.run(query)
