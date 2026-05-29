from fastapi import APIRouter
from sqlalchemy import text

from app.db import get_engine
from app.schemas import OkResponse

router = APIRouter(prefix="/api/v1", tags=["health"])


@router.get("/health", response_model=OkResponse)
async def health() -> OkResponse:
    try:
        with get_engine().connect() as conn:
            conn.execute(text("SELECT 1"))
        return OkResponse(status="ok", message="db reachable")
    except Exception as e:
        return OkResponse(status="degraded", message=f"db error: {e}")