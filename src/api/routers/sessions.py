"""Work session tracking routes."""
import uuid
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import desc, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.database import get_db
from src.api.dependencies import get_current_user
from src.api.schemas import FlowAnalytics, WorkSessionCreate, WorkSessionOut
from src.models.user import User
from src.models.work_session import WorkSession

router = APIRouter()


@router.post("/start", response_model=WorkSessionOut, status_code=status.HTTP_201_CREATED)
async def start_session(
    data: WorkSessionCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Start a new work session."""
    ws = WorkSession(user_id=current_user.id, project_name=data.project_name)
    db.add(ws)
    await db.flush()
    return ws


@router.post("/{session_id}/end", response_model=WorkSessionOut)
async def end_session(
    session_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """End a work session and compute duration."""
    ws = await _get_ws_or_404(session_id, current_user.id, db)
    if ws.ended_at:
        raise HTTPException(status_code=400, detail="Session already ended.")
    ws.ended_at = datetime.utcnow()
    ws.duration_minutes = int((ws.ended_at - ws.started_at).total_seconds() / 60)
    return ws


@router.post("/{session_id}/interrupt", response_model=WorkSessionOut)
async def record_interruption(
    session_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Record an interruption in the current session."""
    ws = await _get_ws_or_404(session_id, current_user.id, db)
    ws.interruptions += 1
    return ws


@router.get("/analytics", response_model=FlowAnalytics)
async def get_analytics(
    period_days: int = 30,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get flow analytics for the current user."""
    from datetime import timedelta, timezone

    since = datetime.now(timezone.utc) - timedelta(days=period_days)
    result = await db.execute(
        select(WorkSession).where(
            WorkSession.user_id == current_user.id,
            WorkSession.started_at >= since,
        )
    )
    sessions = result.scalars().all()

    total = len(sessions)
    focus_hours = sum((s.duration_minutes or 0) for s in sessions) / 60
    avg_mins = (focus_hours * 60 / total) if total else 0
    avg_switches = sum(s.context_switches for s in sessions) / total if total else 0
    avg_latency = (
        sum(s.resumption_latency_minutes or 0 for s in sessions) / total if total else 0
    )

    # Top projects by focus time
    proj_time: dict[str, int] = {}
    for s in sessions:
        p = s.project_name or "Unknown"
        proj_time[p] = proj_time.get(p, 0) + (s.duration_minutes or 0)
    top_projects = [
        {"project": k, "minutes": v}
        for k, v in sorted(proj_time.items(), key=lambda x: -x[1])[:5]
    ]

    return FlowAnalytics(
        user_id=current_user.id,
        period_days=period_days,
        total_sessions=total,
        total_focus_hours=round(focus_hours, 2),
        avg_session_minutes=round(avg_mins, 1),
        avg_context_switches_per_session=round(avg_switches, 2),
        avg_resumption_latency_minutes=round(avg_latency, 2),
        peak_flow_hour=None,  # requires timeseries analysis
        top_projects=top_projects,
    )


@router.get("/", response_model=list[WorkSessionOut])
async def list_sessions(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(WorkSession)
        .where(WorkSession.user_id == current_user.id)
        .order_by(desc(WorkSession.started_at))
        .limit(50)
    )
    return result.scalars().all()


async def _get_ws_or_404(session_id: uuid.UUID, user_id: uuid.UUID, db: AsyncSession) -> WorkSession:
    result = await db.execute(
        select(WorkSession).where(
            WorkSession.id == session_id, WorkSession.user_id == user_id
        )
    )
    ws = result.scalar_one_or_none()
    if not ws:
        raise HTTPException(status_code=404, detail="Session not found.")
    return ws
