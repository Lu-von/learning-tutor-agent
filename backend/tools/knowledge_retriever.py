"""Knowledge retrieval tool backed by ChromaDB vector store."""

from langchain.tools import tool
from services.vector_store import search_documents


@tool
def retrieve_knowledge(query: str) -> str:
    """Search the uploaded learning materials knowledge base for relevant information."""
    docs = search_documents(query, k=4)
    if not docs:
        return "No relevant materials found in the knowledge base. Try uploading documents first."
    return "\n\n---\n\n".join(docs)
