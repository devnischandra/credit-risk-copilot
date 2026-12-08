from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.config import settings
from app.core.database import get_db

router = APIRouter(tags=["Health"])

@router.get("/health")
async def health_check() -> dict[str, str]:
    return {
        "status": "ok",
        "app": settings.APP_NAME,
        "environment": settings.APP_ENV,
    }

@router.get("/health/db")
async def database_health_check(
    db: AsyncSession = Depends(get_db),
) -> dict[str, str | int]:
    try:
        result = await db.execute(text("SELECT 1"))
        scalar_value = result.scalar_one()
        return {
            "status": "ok",
            "database": "connected",
            "select_1": scalar_value,
        }
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Database connection failed: {exc}",
        ) from exc