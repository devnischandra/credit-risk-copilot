from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api import auth, health
from app.core.config import settings
from app.core.database import engine


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield
    await engine.dispose()


def create_application() -> FastAPI:
    app = FastAPI(
        title=settings.APP_NAME,
        debug=settings.DEBUG,
        lifespan=lifespan,
    )

    # Infrastructure health routes
    app.include_router(health.router)

    # Versioned API routes (/api/v1/...)
    app.include_router(auth.router, prefix=settings.API_V1_PREFIX)

    return app


app = create_application()