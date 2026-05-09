"""Document parsing tool for PDF and text files."""

import os
from langchain.tools import tool
from langchain_community.document_loaders import PyPDFLoader, TextLoader


@tool
def parse_document(file_path: str) -> str:
    """Parse a PDF or text file and return its content as plain text."""
    if not os.path.exists(file_path):
        return f"File not found: {file_path}"

    ext = os.path.splitext(file_path)[1].lower()

    try:
        if ext == ".pdf":
            loader = PyPDFLoader(file_path)
            pages = loader.load()
            return "\n\n".join(p.page_content for p in pages)
        elif ext in (".txt", ".md", ".py", ".java", ".cpp", ".js", ".ts"):
            loader = TextLoader(file_path, encoding="utf-8")
            docs = loader.load()
            return "\n\n".join(d.page_content for d in docs)
        else:
            return f"Unsupported file type: {ext}. Supported: pdf, txt, md, py, java, cpp, js, ts"
    except Exception as e:
        return f"Failed to parse document: {e}"
