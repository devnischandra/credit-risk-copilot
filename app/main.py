from fastapi import FastAPI
from app.api.health import router as health_router
from app.core.config import settings


def create_app() -> FastAPI:
    application = FastAPI(
        title=settings.APP_NAME,
        version=settings.APP_VERSION,
        description="Asynchronous credit-risk scoring and LLM underwriting copilot.",
    )
    application.include_router(health_router)
    return application


app = create_app()