# ai-commit

> Generate a clear git commit message from your **staged diff** using an LLM. One small CLI, zero dependencies, works with any OpenAI-compatible API.
>
> Генерит понятное сообщение коммита из **staged-диффа** через LLM. Маленький CLI, без зависимостей, работает с любым OpenAI-совместимым API.

![Python](https://img.shields.io/badge/python-3.8%2B-blue)
![License](https://img.shields.io/badge/license-MIT-green)
![Dependencies](https://img.shields.io/badge/dependencies-none-success)
![CI](https://github.com/dimaad5017-dotcom/ai-commit/actions/workflows/ci.yml/badge.svg)

<p align="center"><img src="docs/demo.svg" alt="ai-commit turning a staged diff into a conventional commit message" width="720"></p>

## Why

You know what you changed; writing the message is the boring part. `ai-commit` reads your staged diff, asks a model for a [Conventional Commits](https://www.conventionalcommits.org) message, and prints it. Review it, or let it commit for you. It calls the API over plain `urllib`, so there's nothing to install beyond Python itself.

## Install

```bash
pip install git+https://github.com/dimaad5017-dotcom/ai-commit
# or, from a clone:
pip install -e .
```

## Setup

It talks to any OpenAI-compatible endpoint. Set your key once:

```bash
export OPENAI_API_KEY=sk-...            # OpenAI, or any compatible provider
# optional, for OpenRouter / a local server / Azure, etc.:
export OPENAI_BASE_URL=https://openrouter.ai/api/v1
export AI_COMMIT_MODEL=gpt-4o-mini
```

## Usage

```bash
git add -p                 # stage what you want to commit
ai-commit                  # print a suggested message
ai-commit -c               # generate AND commit it
ai-commit -m "closes #42"  # give the model a hint
ai-commit --model gpt-4o   # pick a model for one run
```

If nothing is staged it tells you and exits non-zero — it never invents a message from thin air.

## Options

| Flag | Description |
|------|-------------|
| `-m, --message HINT` | extra context to steer the message (intent, issue number) |
| `-c, --commit` | create the commit instead of just printing it |
| `--model` | model name (default `gpt-4o-mini`, or `$AI_COMMIT_MODEL`) |
| `--base-url` | OpenAI-compatible base URL (default OpenAI, or `$OPENAI_BASE_URL`) |
| `--max-chars` | truncate the diff before sending (default `12000`) |

## Exit codes

| Code | Meaning |
|------|---------|
| `0` | a message was produced |
| `1` | nothing staged, or the model/commit failed |
| `2` | no API key, or not a git repo |

## Use as a library

```python
from ai_commit import git, build_messages, clean, complete

diff = git.staged_diff()
messages = build_messages(diff, hint="refactor")
raw = complete(messages, model="gpt-4o-mini", api_key="sk-...")
print(clean(raw))
```

## Зачем (RU)

Ты и так знаешь, что поменял — писать сообщение коммита скучно. `ai-commit` читает твой staged-дифф, просит модель сообщение в стиле Conventional Commits и печатает его. Можно проверить глазами или сразу закоммитить флагом `-c`. Запрос идёт через обычный `urllib`, ставить ничего, кроме Python, не нужно. Если ничего не застейджено — честно говорит об этом и ничего не выдумывает.

```bash
export OPENAI_API_KEY=sk-...
git add -p
ai-commit -c
```

## License

[MIT](LICENSE)
