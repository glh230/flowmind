"""Snapshot model — a point-in-time capture within a Context."""
import uuid
from datetime import datetime
from typing import Any

from sqlalchemy import JSON, DateTime, Float, ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.api.database import Base


class Snapshot(Base):
    """
    A Snapshot is a lightweight, auto-captured moment within a context.
    Think of it like autosave — captured every N minutes or on key events
    (git commit, file save, task switch). Multiple snapshots form a context timeline.
    """
    __tablename__ = "snapshots"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    context_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("contexts.id", ondelete="CASCADE"), nullable=False, index=True
    )

    # Snapshot payload
    trigger: Mapped[str] = mapped_column(String(64), default="manual")  # manual | auto | git_commit | file_save
    open_files: Mapped[list[str]] = mapped_column(JSON, default=list)
    terminal_commands: Mapped[list[str]] = mapped_column(JSON, default=list)
    git_status: Mapped[str | None] = mapped_column(Text, nullable=True)
    focus_score: Mapped[float | None] = mapped_column(Float, nullable=True)  # 0-1 AI-estimated focus level
    raw_payload: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)  # arbitrary extension data

    captured_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, index=True)

    # Relationships
    context: Mapped["Context"] = relationship(back_populates="snapshots")

    def __repr__(self) -> str:
        return f"<Snapshot id={self.id} trigger={self.trigger} at={self.captured_at}>"
