"""Command-line entry point for ai-commit."""

from __future__ import annotations

import argparse
import os
import sys

from . import git, llm, prompt


def _build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="ai-commit",
        description="Generate a git commit message from your staged diff using an LLM.",
    )
    p.add_argument(
        "-m",
        "--message",
        metavar="HINT",
        help="extra context to steer the message (e.g. an issue number or intent)",
    )
    p.add_argument(
        "--model",
        default=os.environ.get("AI_COMMIT_MODEL", llm.DEFAULT_MODEL),
        help=f"model name (default: {llm.DEFAULT_MODEL}, or $AI_COMMIT_MODEL)",
    )
    p.add_argument(
        "--base-url",
        default=os.environ.get("OPENAI_BASE_URL", llm.DEFAULT_BASE_URL),
        help="OpenAI-compatible base URL (default: OpenAI, or $OPENAI_BASE_URL)",
    )
    p.add_argument(
        "-c",
        "--commit",
        action="store_true",
        help="create the commit instead of just printing the message",
    )
    p.add_argument(
        "--max-chars",
        type=int,
        default=12000,
        help="truncate the diff to this many characters (default: 12000)",
    )
    return p


def main(argv: list[str] | None = None) -> int:
    args = _build_parser().parse_args(argv)

    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        print(
            "error: set OPENAI_API_KEY (any OpenAI-compatible key works)",
            file=sys.stderr,
        )
        return 2

    try:
        diff = git.staged_diff()
    except git.GitError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    if not diff.strip():
        print(
            "error: nothing staged — stage your changes with `git add` first",
            file=sys.stderr,
        )
        return 1

    diff = prompt.truncate(diff, args.max_chars)
    messages = prompt.build_messages(diff, hint=args.message)

    try:
        raw = llm.complete(
            messages,
            model=args.model,
            api_key=api_key,
            base_url=args.base_url,
        )
    except llm.LLMError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    message = prompt.clean(raw)
    if not message:
        print("error: the model returned an empty message", file=sys.stderr)
        return 1

    if args.commit:
        try:
            git.commit(message)
        except git.GitError as exc:
            print(f"error: git commit failed: {exc}", file=sys.stderr)
            print(message, file=sys.stderr)
            return 1

    print(message)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
