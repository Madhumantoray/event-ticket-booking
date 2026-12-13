from fastapi import FastAPI

from app.api.routes import auth, bookings, events, health


def create_app() -> FastAPI:
    app = FastAPI(
        title="Event Ticket Booking API",
        description="REST API for discovering events and booking tickets.",
        version="0.2.0",
    )
    app.include_router(health.router, prefix="/api")
    app.include_router(auth.router, prefix="/api")
    app.include_router(events.router, prefix="/api")
    app.include_router(bookings.router, prefix="/api")
    return app


app = create_app()
