"""Snapshot routes — lightweight auto-capture endpoints."""
import uuid

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy import desc, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.database import get_db
from src.api.dependencies import get_current_user
from src.api.schemas import SnapshotCreate, SnapshotOut
from src.models.snapshot import Snapshot
from src.models.user import User

router = APIRouter()


@router.post("/", response_model=SnapshotOut, status_code=status.HTTP_201_CREATED)
async def create_snapshot(
    data: SnapshotCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Record a new snapshot. Called by IDE extension or CLI agent."""
    snap = Snapshot(**data.model_dump())
    db.add(snap)
    await db.flush()
    return snap


@router.get("/{context_id}", response_model=list[SnapshotOut])
async def list_snapshots(
    context_id: uuid.UUID,
    limit: int = Query(50, ge=1, le=200),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List snapshots for a context (most recent first)."""
    result = await db.execute(
        select(Snapshot)
        .where(Snapshot.context_id == context_id)
        .order_by(desc(Snapshot.captured_at))
        .limit(limit)
    )
    return result.scalars().all()
