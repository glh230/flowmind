"""Health check endpoints."""
from fastapi import APIRouter

router = APIRouter()


@router.get("/health", summary="Health check")
async def health():
    return {"status": "ok", "service": "flowmind-api"}


@router.get("/ping")
async def ping():
    return "pong"
