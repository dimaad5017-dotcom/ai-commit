"""Build the LLM prompt and clean up its reply."""

from __future__ import annotations

SYSTEM = (
    "You write git commit messages. Given a staged diff, produce ONE commit "
    "message in Conventional Commits style: `type(scope): summary`, where type "
    "is one of feat, fix, docs, style, refactor, perf, test, build, ci, chore. "
    "Keep the summary in the imperative mood and under 72 characters. Add a short "
    "body (wrapped at ~72 chars) only when the change is non-trivial. Output only "
    "the commit message — no code fences, no preamble, no explanation."
)


def truncate(diff: str, max_chars: int) -> str:
    """Cap the diff length so a huge change still fits the context window."""
    if max_chars <= 0 or len(diff) <= max_chars:
        return diff
    head = diff[:max_chars]
    return head + "\n\n[... diff truncated, {} of {} characters shown ...]".format(
        max_chars, len(diff)
    )


def build_messages(diff: str, hint: str | None = None) -> list[dict[str, str]]:
    user = "Staged diff:\n\n" + diff
    if hint:
        user = f"Extra context from the author: {hint}\n\n" + user
    return [
        {"role": "system", "content": SYSTEM},
        {"role": "user", "content": user},
    ]


def clean(message: str) -> str:
    """Strip code fences and stray whitespace the model sometimes adds."""
    text = message.strip()
    if text.startswith("```"):
        lines = text.splitlines()
        if lines and lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        text = "\n".join(lines).strip()
    return text
