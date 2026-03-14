"""WorkSession model — tracks active dev sessions for flow analytics."""
import uuid
from datetime import datetime

from sqlalchemy import DateTime, Float, ForeignKey, Integer, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.api.database import Base


class WorkSession(Base):
    """
    A WorkSession tracks a contiguous block of development work.
    Used to measure flow state duration, context switch frequency,
    and resumption latency (time to get back to productive coding).
    """
    __tablename__ = "work_sessions"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )

    project_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    started_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, index=True)
    ended_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    duration_minutes: Mapped[int | None] = mapped_column(Integer, nullable=True)

    # Flow metrics
    context_switches: Mapped[int] = mapped_column(Integer, default=0)
    interruptions: Mapped[int] = mapped_column(Integer, default=0)
    average_focus_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    resumption_latency_minutes: Mapped[float | None] = mapped_column(Float, nullable=True)

    # Relationships
    user: Mapped["User"] = relationship(back_populates="work_sessions")

    def __repr__(self) -> str:
        return f"<WorkSession id={self.id} project={self.project_name} started={self.started_at}>"
