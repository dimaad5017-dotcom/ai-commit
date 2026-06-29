import pytest

from ai_commit import cli, git, llm


@pytest.fixture
def fake_key(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")


def test_missing_key_returns_2(monkeypatch, capsys):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    assert cli.main([]) == 2
    assert "OPENAI_API_KEY" in capsys.readouterr().err


def test_nothing_staged_returns_1(fake_key, monkeypatch, capsys):
    monkeypatch.setattr(git, "staged_diff", lambda: "   \n")
    assert cli.main([]) == 1
    assert "nothing staged" in capsys.readouterr().err


def test_git_error_returns_2(fake_key, monkeypatch, capsys):
    def boom():
        raise git.GitError("not a git repo")

    monkeypatch.setattr(git, "staged_diff", boom)
    assert cli.main([]) == 2
    assert "not a git repo" in capsys.readouterr().err


def test_happy_path_prints_message(fake_key, monkeypatch, capsys):
    monkeypatch.setattr(git, "staged_diff", lambda: "diff --git a b\n+code")
    captured = {}

    def fake_complete(messages, **kwargs):
        captured["messages"] = messages
        captured["model"] = kwargs["model"]
        return "feat(core): add thing"

    monkeypatch.setattr(llm, "complete", fake_complete)
    assert cli.main([]) == 0
    assert capsys.readouterr().out.strip() == "feat(core): add thing"
    assert captured["model"] == llm.DEFAULT_MODEL


def test_commit_flag_calls_git_commit(fake_key, monkeypatch):
    monkeypatch.setattr(git, "staged_diff", lambda: "diff --git a b")
    monkeypatch.setattr(llm, "complete", lambda *a, **k: "fix: thing")
    committed = {}
    monkeypatch.setattr(git, "commit", lambda msg: committed.setdefault("msg", msg))
    assert cli.main(["-c"]) == 0
    assert committed["msg"] == "fix: thing"


def test_llm_error_returns_1(fake_key, monkeypatch, capsys):
    monkeypatch.setattr(git, "staged_diff", lambda: "diff --git a b")

    def boom(*a, **k):
        raise llm.LLMError("rate limited")

    monkeypatch.setattr(llm, "complete", boom)
    assert cli.main([]) == 1
    assert "rate limited" in capsys.readouterr().err
