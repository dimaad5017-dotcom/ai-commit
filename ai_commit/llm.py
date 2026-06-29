"""Call an OpenAI-compatible chat-completions endpoint using only the stdlib."""

from __future__ import annotations

import json
import urllib.error
import urllib.request

DEFAULT_MODEL = "gpt-4o-mini"
DEFAULT_BASE_URL = "https://api.openai.com/v1"


class LLMError(Exception):
    pass


def _post_json(url: str, payload: dict, headers: dict, timeout: int) -> dict:
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")[:300]
        raise LLMError(f"API returned HTTP {exc.code}: {body}") from exc
    except urllib.error.URLError as exc:
        raise LLMError(f"could not reach {url}: {exc.reason}") from exc
    except json.JSONDecodeError as exc:
        raise LLMError("API returned a non-JSON response") from exc


def complete(
    messages: list[dict[str, str]],
    *,
    model: str,
    api_key: str,
    base_url: str = DEFAULT_BASE_URL,
    temperature: float = 0.2,
    timeout: int = 60,
) -> str:
    """Send a chat completion request and return the assistant's text."""
    url = base_url.rstrip("/") + "/chat/completions"
    payload = {"model": model, "messages": messages, "temperature": temperature}
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    data = _post_json(url, payload, headers, timeout)
    try:
        return data["choices"][0]["message"]["content"]
    except (KeyError, IndexError, TypeError) as exc:
        raise LLMError("unexpected API response shape") from exc
