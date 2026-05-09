"""LLM service wrapper providing unified interface for LangChain models."""

from langchain_openai import ChatOpenAI
from langchain_core.messages import BaseMessage
import config


def get_llm(temperature: float | None = None, streaming: bool = False) -> ChatOpenAI:
    """Create a ChatOpenAI instance with application config."""
    return ChatOpenAI(
        model=config.LLM_MODEL,
        api_key=config.LLM_API_KEY,
        base_url=config.LLM_BASE_URL,
        temperature=temperature if temperature is not None else config.LLM_TEMPERATURE,
        streaming=streaming,
    )


def get_streaming_llm() -> ChatOpenAI:
    """Create a streaming ChatOpenAI for SSE endpoints."""
    return get_llm(streaming=True)
