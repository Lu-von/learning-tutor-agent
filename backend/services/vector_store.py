"""ChromaDB vector store for RAG knowledge retrieval."""

import os
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import Chroma
from langchain_text_splitters import RecursiveCharacterTextSplitter
import config


_embeddings: OpenAIEmbeddings | None = None
_vector_store: Chroma | None = None


def _get_embeddings() -> OpenAIEmbeddings:
    global _embeddings
    if _embeddings is None:
        _embeddings = OpenAIEmbeddings(
            api_key=config.LLM_API_KEY,
            base_url=config.LLM_BASE_URL,
            model="text-embedding-3-small",
        )
    return _embeddings


def get_vector_store() -> Chroma:
    """Get or create the ChromaDB vector store."""
    global _vector_store
    if _vector_store is None:
        persist_dir = config.CHROMA_PERSIST_DIR
        os.makedirs(persist_dir, exist_ok=True)
        _vector_store = Chroma(
            collection_name=config.CHROMA_COLLECTION,
            embedding_function=_get_embeddings(),
            persist_directory=persist_dir,
        )
    return _vector_store


def add_documents(texts: list[str], metadatas: list[dict] | None = None) -> int:
    """Split and index documents into the vector store. Returns chunk count."""
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000, chunk_overlap=200
    )
    chunks = splitter.create_documents(texts, metadatas=metadatas)
    get_vector_store().add_documents(chunks)
    return len(chunks)


def search_documents(query: str, k: int = 4) -> list[str]:
    """Search the vector store for relevant documents."""
    docs = get_vector_store().similarity_search(query, k=k)
    return [doc.page_content for doc in docs]
