from fastapi import FastAPI
from app.api.health import router as health_router
from app.core.config import settings

def create_application() -> FastAPI:
    application = FastAPI(
        title=settings.APP_NAME,
        debug=settings.DEBUG,
    )
    application.include_router(health_router)
    return application

app = create_application()