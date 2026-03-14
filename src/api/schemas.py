"""
Pydantic schemas (request/response validation) for FlowMind API.
"""
import uuid
from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, EmailStr, Field

# --- Auth ---

class UserRegister(BaseModel):
    email: EmailStr
    username: str = Field(min_length=3, max_length=64, pattern=r"^[a-zA-Z0-9_-]+$")
    password: str = Field(min_length=8, max_length=128)
    full_name: str | None = Field(None, max_length=255)


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int  # seconds


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    email: str
    username: str
    full_name: str | None
    is_active: bool
    created_at: datetime


# --- Contexts ---

class ContextCreate(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    project_name: str | None = Field(None, max_length=255)
    branch_name: str | None = Field(None, max_length=255)
    repo_url: str | None = Field(None, max_length=512)
    open_files: list[str] = Field(default_factory=list, max_length=200)
    recent_commands: list[str] = Field(default_factory=list, max_length=100)
    git_diff_summary: str | None = Field(None, max_length=10000)
    linked_issues: list[dict[str, Any]] = Field(default_factory=list)
    notes: str | None = Field(None, max_length=5000)
    extra_metadata: dict[str, Any] = Field(default_factory=dict)


class ContextUpdate(BaseModel):
    title: str | None = Field(None, min_length=1, max_length=255)
    notes: str | None = None
    open_files: list[str] | None = None
    recent_commands: list[str] | None = None
    git_diff_summary: str | None = None
    linked_issues: list[dict[str, Any]] | None = None
    is_archived: bool | None = None


class ContextOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    user_id: uuid.UUID
    title: str
    project_name: str | None
    branch_name: str | None
    repo_url: str | None
    open_files: list[str]
    recent_commands: list[str]
    git_diff_summary: str | None
    linked_issues: list[dict[str, Any]]
    notes: str | None
    ai_summary: str | None
    ai_next_steps: list[str]
    ai_generated_at: datetime | None
    is_archived: bool
    created_at: datetime
    updated_at: datetime


class ContextResumption(BaseModel):
    """Response when a developer asks to resume a context."""
    context_id: uuid.UUID
    title: str
    project_name: str | None
    branch_name: str | None
    ai_summary: str
    ai_next_steps: list[str]
    open_files: list[str]
    git_diff_summary: str | None
    linked_issues: list[dict[str, Any]]
    time_since_capture: str  # human-readable (e.g. "2 hours ago")


# --- Snapshots ---

class SnapshotCreate(BaseModel):
    context_id: uuid.UUID
    trigger: str = Field(default="manual", pattern=r"^(manual|auto|git_commit|file_save|task_switch)$")
    open_files: list[str] = Field(default_factory=list)
    terminal_commands: list[str] = Field(default_factory=list)
    git_status: str | None = None
    raw_payload: dict[str, Any] = Field(default_factory=dict)


class SnapshotOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    context_id: uuid.UUID
    trigger: str
    open_files: list[str]
    terminal_commands: list[str]
    git_status: str | None
    focus_score: float | None
    captured_at: datetime


# --- Work Sessions ---

class WorkSessionCreate(BaseModel):
    project_name: str | None = Field(None, max_length=255)


class WorkSessionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    user_id: uuid.UUID
    project_name: str | None
    started_at: datetime
    ended_at: datetime | None
    duration_minutes: int | None
    context_switches: int
    interruptions: int
    average_focus_score: float | None
    resumption_latency_minutes: float | None


# --- Analytics ---

class FlowAnalytics(BaseModel):
    user_id: uuid.UUID
    period_days: int
    total_sessions: int
    total_focus_hours: float
    avg_session_minutes: float
    avg_context_switches_per_session: float
    avg_resumption_latency_minutes: float
    peak_flow_hour: int | None  # 0-23
    top_projects: list[dict[str, Any]]
