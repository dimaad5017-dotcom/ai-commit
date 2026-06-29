"""Thin wrappers around the git CLI."""

from __future__ import annotations

import subprocess


class GitError(Exception):
    pass


def _run(args: list[str]) -> str:
    try:
        result = subprocess.run(
            ["git", *args],
            capture_output=True,
            text=True,
            check=True,
        )
    except FileNotFoundError as exc:
        raise GitError("git is not installed or not on PATH") from exc
    except subprocess.CalledProcessError as exc:
        message = (exc.stderr or exc.stdout or "").strip()
        raise GitError(message or f"git {' '.join(args)} failed") from exc
    return result.stdout


def staged_diff() -> str:
    """Return the diff of staged changes, without color codes."""
    return _run(["diff", "--cached", "--no-color"])


def staged_files() -> list[str]:
    """Return the list of staged file paths."""
    out = _run(["diff", "--cached", "--name-only"])
    return [line for line in out.splitlines() if line.strip()]


def commit(message: str) -> None:
    """Create a commit with the given message."""
    _run(["commit", "-m", message])
