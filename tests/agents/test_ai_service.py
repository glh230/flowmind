"""Tests for FlowMind AI service (fallback path)."""
from unittest.mock import MagicMock, patch

import pytest


def _make_context(**kwargs):
    """Create a mock Context object."""
    ctx = MagicMock()
    ctx.title = kwargs.get("title", "Fix auth bug")
    ctx.project_name = kwargs.get("project_name", "my-api")
    ctx.branch_name = kwargs.get("branch_name", "feature/auth-fix")
    ctx.open_files = kwargs.get("open_files", ["src/auth.py", "tests/test_auth.py"])
    ctx.recent_commands = kwargs.get("recent_commands", ["pytest tests/test_auth.py", "git diff"])
    ctx.git_diff_summary = kwargs.get("git_diff_summary", "Modified auth.py: added token refresh logic")
    ctx.linked_issues = kwargs.get("linked_issues", [{"id": "42", "title": "Token refresh fails"}])
    ctx.notes = kwargs.get("notes", "Need to check the refresh endpoint on line 87")
    return ctx


@pytest.mark.asyncio
async def test_fallback_summary_contains_title():
    """Fallback brief includes the task title."""
    from src.services.ai_service import _generate_fallback
    ctx = _make_context(title="Refactor database layer")
    summary, steps = _generate_fallback(ctx)
    assert "Refactor database layer" in summary


@pytest.mark.asyncio
async def test_fallback_next_steps_not_empty():
    """Fallback returns at least one next step."""
    from src.services.ai_service import _generate_fallback
    ctx = _make_context()
    summary, steps = _generate_fallback(ctx)
    assert len(steps) >= 1


@pytest.mark.asyncio
async def test_fallback_includes_open_files():
    """Fallback mentions the first open file."""
    from src.services.ai_service import _generate_fallback
    ctx = _make_context(open_files=["src/main.py", "src/models.py"])
    summary, steps = _generate_fallback(ctx)
    assert any("src/main.py" in s for s in steps)


@pytest.mark.asyncio
async def test_generate_brief_uses_fallback_when_no_key(monkeypatch):
    """generate_resumption_brief uses fallback when OPENAI_API_KEY is empty."""
    monkeypatch.setenv("OPENAI_API_KEY", "")
    from src.services import ai_service
    ai_service.OPENAI_API_KEY = ""

    ctx = _make_context()
    summary, steps = await ai_service.generate_resumption_brief(ctx)
    assert isinstance(summary, str)
    assert len(summary) > 0
    assert isinstance(steps, list)


@pytest.mark.asyncio
async def test_generate_brief_falls_back_on_api_error(monkeypatch):
    """generate_resumption_brief falls back gracefully on API error."""
    monkeypatch.setenv("OPENAI_API_KEY", "fake-key")
    from src.services import ai_service
    ai_service.OPENAI_API_KEY = "fake-key"

    with patch.object(ai_service, "_generate_with_openai", side_effect=Exception("network error")):
        ctx = _make_context()
        summary, steps = await ai_service.generate_resumption_brief(ctx)
    assert isinstance(summary, str)
    assert len(steps) >= 1
