"""ai-commit — generate a git commit message from your staged diff using an LLM."""

from .git import staged_diff, staged_files, commit
from .llm import complete, LLMError, DEFAULT_MODEL, DEFAULT_BASE_URL
from .prompt import build_messages, clean, truncate

__version__ = "0.1.0"

__all__ = [
    "staged_diff",
    "staged_files",
    "commit",
    "complete",
    "LLMError",
    "DEFAULT_MODEL",
    "DEFAULT_BASE_URL",
    "build_messages",
    "clean",
    "truncate",
]
