import subprocess

import pytest

from ai_commit import git


def test_staged_files_filters_blanks(monkeypatch):
    monkeypatch.setattr(git, "_run", lambda args: "a.py\n\nb.py\n")
    assert git.staged_files() == ["a.py", "b.py"]


def test_run_raises_giterror_when_git_missing(monkeypatch):
    def boom(*args, **kwargs):
        raise FileNotFoundError

    monkeypatch.setattr(subprocess, "run", boom)
    with pytest.raises(git.GitError):
        git._run(["status"])


def test_run_raises_giterror_on_nonzero(monkeypatch):
    def fail(*args, **kwargs):
        raise subprocess.CalledProcessError(1, "git", stderr="boom")

    monkeypatch.setattr(subprocess, "run", fail)
    with pytest.raises(git.GitError, match="boom"):
        git._run(["status"])
