from fastapi import FastAPI

from app.api.routes.health import router as health_router


def create_app() -> FastAPI:
    app = FastAPI(
        title="Event Ticket Booking API",
        description="REST API for discovering events and booking tickets.",
        version="0.1.0",
    )
    app.include_router(health_router, prefix="/api")
    return app


app = create_app()
