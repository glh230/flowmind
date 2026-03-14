"""
FlowMind AI Service — generates developer context resumption briefs.

Uses OpenAI (or any OpenAI-compatible endpoint) to summarize captured
developer context and produce actionable next steps. Falls back to a
deterministic rule-based summary if the AI service is unavailable.
"""
import json
import logging
import os
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from src.models.context import Context

logger = logging.getLogger(__name__)

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
OPENAI_BASE_URL = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")
AI_MODEL = os.getenv("AI_MODEL", "gpt-4o-mini")


def _build_context_prompt(ctx: "Context") -> str:
    """Build a structured prompt from captured developer context."""
    lines = [
        "You are FlowMind, an AI assistant helping a developer resume their work quickly.",
        "The developer is returning to a task after a break. Here is their captured context:\n",
        f"**Project:** {ctx.project_name or 'Unknown'}",
        f"**Branch:** {ctx.branch_name or 'Unknown'}",
        f"**Task Title:** {ctx.title}",
    ]
    if ctx.open_files:
        lines.append(f"**Open Files:** {', '.join(ctx.open_files[:20])}")
    if ctx.recent_commands:
        lines.append(f"**Recent Terminal Commands:** {'; '.join(ctx.recent_commands[-10:])}")
    if ctx.git_diff_summary:
        lines.append(f"**Git Diff Summary:** {ctx.git_diff_summary[:2000]}")
    if ctx.linked_issues:
        issues_str = ", ".join(
            f"#{i.get('id', '?')}: {i.get('title', 'unknown')}" for i in ctx.linked_issues[:5]
        )
        lines.append(f"**Linked Issues:** {issues_str}")
    if ctx.notes:
        lines.append(f"**Developer Notes:** {ctx.notes[:1000]}")

    lines.append(
        "\nProvide a JSON response with two keys:\n"
        "- 'summary': a concise 3-5 sentence paragraph that helps the developer instantly recall "
        "what they were doing, the current state, and any blockers or decisions pending.\n"
        "- 'next_steps': a list of 3-5 concrete, actionable next steps to resume work.\n"
        "Keep it focused, practical, and jargon-appropriate for a developer."
    )
    return "\n".join(lines)


async def generate_resumption_brief(ctx: "Context") -> tuple[str, list[str]]:
    """
    Generate an AI-powered resumption brief for the given Context.
    Returns (summary_text, next_steps_list).
    Falls back to rule-based generation if AI is unavailable.
    """
    if OPENAI_API_KEY:
        try:
            return await _generate_with_openai(ctx)
        except Exception as e:
            logger.warning(f"OpenAI call failed, using fallback: {e}")

    return _generate_fallback(ctx)


async def _generate_with_openai(ctx: "Context") -> tuple[str, list[str]]:
    """Call OpenAI (or compatible) API to generate a brief."""
    import httpx

    prompt = _build_context_prompt(ctx)
    payload = {
        "model": AI_MODEL,
        "messages": [{"role": "user", "content": prompt}],
        "response_format": {"type": "json_object"},
        "max_tokens": 800,
        "temperature": 0.4,
    }
    headers = {
        "Authorization": f"Bearer {OPENAI_API_KEY}",
        "Content-Type": "application/json",
    }

    async with httpx.AsyncClient(timeout=30) as client:
        resp = await client.post(
            f"{OPENAI_BASE_URL}/chat/completions",
            json=payload,
            headers=headers,
        )
        resp.raise_for_status()
        data = resp.json()
        content = data["choices"][0]["message"]["content"]
        parsed = json.loads(content)
        summary = parsed.get("summary", "Context captured.")
        next_steps = parsed.get("next_steps", [])
        if isinstance(next_steps, str):
            next_steps = [next_steps]
        return summary, next_steps[:5]


def _generate_fallback(ctx: "Context") -> tuple[str, list[str]]:
    """
    Rule-based fallback brief when AI is unavailable.
    Produces a useful summary from structured context fields.
    """
    parts = []
    if ctx.project_name:
        parts.append(f"You were working on **{ctx.project_name}**")
        if ctx.branch_name:
            parts.append(f" on branch `{ctx.branch_name}`")
    parts.append(f" — task: **{ctx.title}**.")

    if ctx.open_files:
        parts.append(
            f" You had {len(ctx.open_files)} file(s) open, including `{ctx.open_files[0]}`."
        )
    if ctx.git_diff_summary:
        parts.append(f" Recent git activity: {ctx.git_diff_summary[:200]}.")
    if ctx.notes:
        parts.append(f' Your note: "{ctx.notes[:200]}".')

    summary = "".join(parts)

    next_steps: list[str] = []
    if ctx.open_files:
        next_steps.append(f"Re-open {ctx.open_files[0]} and review recent changes.")
    if ctx.linked_issues:
        issue = ctx.linked_issues[0]
        next_steps.append(f"Check issue #{issue.get('id', '?')}: {issue.get('title', '')}")
    if ctx.recent_commands:
        next_steps.append(f"Re-run last command: `{ctx.recent_commands[-1]}`")
    next_steps.append("Run tests to confirm current state: `pytest` or `npm test`.")
    next_steps.append("Review git diff to see pending changes before continuing.")

    return summary, next_steps[:5]
