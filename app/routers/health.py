from fastapi import APIRouter
from sqlalchemy import text

from app.db import DbSession

router = APIRouter(prefix="/api/health", tags=["health"])


@router.get("")
def health() -> dict[str, str]:
    """Is the app running?"""
    return {"status": "ok"}


@router.get("/db")
def health_db(db: DbSession) -> dict[str, str]:
    """Can the app reach the database?"""
    db.execute(text("SELECT 1"))
    return {"database": "ok"}
