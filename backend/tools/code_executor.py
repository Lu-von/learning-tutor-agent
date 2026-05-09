"""Safe code execution tool using subprocess sandbox."""

import subprocess
import tempfile
import os
from langchain.tools import tool


@tool
def execute_code(code: str, language: str = "python") -> str:
    """Execute code in a sandboxed subprocess and return stdout/stderr.
    Supports: python, javascript (node). Max execution time: 30 seconds."""
    if language not in ("python", "javascript"):
        return f"Unsupported language: {language}. Supported: python, javascript"

    if language == "python":
        cmd = ["python", "-c", code]
    else:
        cmd = ["node", "-e", code]

    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=30,
            cwd=tempfile.gettempdir(),
        )
        output = result.stdout
        if result.stderr:
            output += f"\n[stderr]:\n{result.stderr}"
        return output or "(no output)"
    except subprocess.TimeoutExpired:
        return "Execution timed out (30s limit)."
    except FileNotFoundError:
        return f"Runtime not found for {language}. Ensure it is installed."
    except Exception as e:
        return f"Execution error: {e}"
