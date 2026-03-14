"""
FlowMind API - AI Developer Context Preservation & Resumption Tool
Main FastAPI application entry point.
"""
import logging
import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware

from src.api.database import init_db
from src.api.routers import auth, contexts, health, sessions, snapshots

# Configure structured logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan: startup and shutdown events."""
    logger.info("FlowMind API starting up...")
    await init_db()
    logger.info("Database initialized.")
    yield
    logger.info("FlowMind API shutting down.")


app = FastAPI(
    title="FlowMind API",
    description=(
        "AI-powered developer context preservation and resumption. "
        "Capture your flow state and resume it instantly."
    ),
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    lifespan=lifespan,
)

# --- Middleware ---
allowed_origins = os.getenv("ALLOWED_ORIGINS", "http://localhost:3000").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=os.getenv("ALLOWED_HOSTS", "localhost,127.0.0.1").split(","),
)

# --- Routers ---
app.include_router(health.router, tags=["health"])
app.include_router(auth.router, prefix="/auth", tags=["auth"])
app.include_router(contexts.router, prefix="/contexts", tags=["contexts"])
app.include_router(sessions.router, prefix="/sessions", tags=["sessions"])
app.include_router(snapshots.router, prefix="/snapshots", tags=["snapshots"])


@app.get("/")
async def root():
    return {
        "service": "FlowMind API",
        "version": "1.0.0",
        "status": "running",
        "docs": "/docs",
    }
