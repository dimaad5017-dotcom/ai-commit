from ai_commit import prompt


def test_build_messages_has_system_and_diff():
    messages = prompt.build_messages("diff --git a b")
    assert messages[0]["role"] == "system"
    assert "Conventional Commits" in messages[0]["content"]
    assert messages[1]["role"] == "user"
    assert "diff --git a b" in messages[1]["content"]


def test_build_messages_includes_hint():
    messages = prompt.build_messages("some diff", hint="closes #42")
    assert "closes #42" in messages[1]["content"]


def test_truncate_caps_length_and_notes_it():
    diff = "x" * 100
    out = prompt.truncate(diff, 20)
    assert out.startswith("x" * 20)
    assert "truncated" in out
    assert "100" in out


def test_truncate_keeps_short_diff_unchanged():
    assert prompt.truncate("short", 1000) == "short"


def test_clean_strips_code_fences():
    raw = "```\nfeat: add thing\n```"
    assert prompt.clean(raw) == "feat: add thing"


def test_clean_strips_language_fence():
    raw = "```text\nfix(api): handle 401\n```"
    assert prompt.clean(raw) == "fix(api): handle 401"


def test_clean_trims_whitespace():
    assert prompt.clean("  feat: x  \n") == "feat: x"
