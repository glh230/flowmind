"""Context model — a captured developer work context."""
import uuid
from datetime import datetime
from typing import Any

from sqlalchemy import JSON, DateTime, ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.api.database import Base


class Context(Base):
    """
    A Context represents a captured snapshot of a developer's mental state:
    open files, recent git diff, active issue, terminal commands, notes.
    """
    __tablename__ = "contexts"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    project_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    branch_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    repo_url: Mapped[str | None] = mapped_column(String(512), nullable=True)

    # Raw captured data
    open_files: Mapped[list[str]] = mapped_column(JSON, default=list)   # list of file paths
    recent_commands: Mapped[list[str]] = mapped_column(JSON, default=list)  # terminal history
    git_diff_summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    linked_issues: Mapped[list[dict[str, Any]]] = mapped_column(JSON, default=list)  # [{id, title, url}]
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)  # developer-written notes
    extra_metadata: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)

    # AI-generated resumption brief
    ai_summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    ai_next_steps: Mapped[list[str]] = mapped_column(JSON, default=list)
    ai_generated_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    # Status
    is_archived: Mapped[bool] = mapped_column(default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    # Relationships
    user: Mapped["User"] = relationship(back_populates="contexts")
    snapshots: Mapped[list["Snapshot"]] = relationship(back_populates="context", cascade="all, delete-orphan")

    def __repr__(self) -> str:
        return f"<Context id={self.id} title={self.title!r}>"
