"""
Context CRUD routes — the core of FlowMind.
"""
import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import desc, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.database import get_db
from src.api.dependencies import get_current_user
from src.api.schemas import ContextCreate, ContextOut, ContextResumption, ContextUpdate
from src.models.context import Context
from src.models.user import User
from src.services.ai_service import generate_resumption_brief

router = APIRouter()


def _time_ago(dt: datetime) -> str:
    """Return a human-readable 'X ago' string."""
    now = datetime.now(timezone.utc)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    delta = now - dt
    minutes = int(delta.total_seconds() / 60)
    if minutes < 60:
        return f"{minutes} minute{'s' if minutes != 1 else ''} ago"
    hours = minutes // 60
    if hours < 24:
        return f"{hours} hour{'s' if hours != 1 else ''} ago"
    days = hours // 24
    return f"{days} day{'s' if days != 1 else ''} ago"


@router.post("/", response_model=ContextOut, status_code=status.HTTP_201_CREATED)
async def create_context(
    data: ContextCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Create a new developer context capture."""
    ctx = Context(
        user_id=current_user.id,
        **data.model_dump(),
    )
    db.add(ctx)
    await db.flush()
    # Trigger async AI brief generation (best-effort, non-blocking)
    try:
        summary, next_steps = await generate_resumption_brief(ctx)
        ctx.ai_summary = summary
        ctx.ai_next_steps = next_steps
        ctx.ai_generated_at = datetime.utcnow()
    except Exception:
        pass  # AI generation is non-critical; context still saved
    return ctx


@router.get("/", response_model=list[ContextOut])
async def list_contexts(
    archived: bool = Query(False),
    project: str | None = Query(None),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List contexts for the current user."""
    q = (
        select(Context)
        .where(Context.user_id == current_user.id, Context.is_archived == archived)
        .order_by(desc(Context.updated_at))
        .limit(limit)
        .offset(offset)
    )
    if project:
        q = q.where(Context.project_name == project)
    result = await db.execute(q)
    return result.scalars().all()


@router.get("/{context_id}", response_model=ContextOut)
async def get_context(
    context_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    ctx = await _get_or_404(context_id, current_user.id, db)
    return ctx


@router.patch("/{context_id}", response_model=ContextOut)
async def update_context(
    context_id: uuid.UUID,
    data: ContextUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Partially update a context."""
    ctx = await _get_or_404(context_id, current_user.id, db)
    for field, value in data.model_dump(exclude_none=True).items():
        setattr(ctx, field, value)
    return ctx


@router.delete("/{context_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_context(
    context_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    ctx = await _get_or_404(context_id, current_user.id, db)
    await db.delete(ctx)


@router.post("/{context_id}/resume", response_model=ContextResumption)
async def resume_context(
    context_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Generate (or return cached) an AI resumption brief for a context.
    This is the core FlowMind endpoint: 'bring me back into flow state'.
    """
    ctx = await _get_or_404(context_id, current_user.id, db)

    # Regenerate if stale or missing
    if not ctx.ai_summary:
        try:
            summary, next_steps = await generate_resumption_brief(ctx)
            ctx.ai_summary = summary
            ctx.ai_next_steps = next_steps
            ctx.ai_generated_at = datetime.utcnow()
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail=f"AI service unavailable: {e}",
            )

    return ContextResumption(
        context_id=ctx.id,
        title=ctx.title,
        project_name=ctx.project_name,
        branch_name=ctx.branch_name,
        ai_summary=ctx.ai_summary,
        ai_next_steps=ctx.ai_next_steps,
        open_files=ctx.open_files,
        git_diff_summary=ctx.git_diff_summary,
        linked_issues=ctx.linked_issues,
        time_since_capture=_time_ago(ctx.updated_at),
    )


@router.post("/{context_id}/regenerate-brief", response_model=ContextOut)
async def regenerate_brief(
    context_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Force-regenerate the AI summary for a context."""
    ctx = await _get_or_404(context_id, current_user.id, db)
    summary, next_steps = await generate_resumption_brief(ctx)
    ctx.ai_summary = summary
    ctx.ai_next_steps = next_steps
    ctx.ai_generated_at = datetime.utcnow()
    return ctx


async def _get_or_404(context_id: uuid.UUID, user_id: uuid.UUID, db: AsyncSession) -> Context:
    result = await db.execute(
        select(Context).where(Context.id == context_id, Context.user_id == user_id)
    )
    ctx = result.scalar_one_or_none()
    if not ctx:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Context not found.")
    return ctx
