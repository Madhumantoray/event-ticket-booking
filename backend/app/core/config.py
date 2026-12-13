from pathlib import Path

from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Event Ticket Booking API"
    environment: str = "development"
    database_url: str = "postgresql+psycopg://event_user:event_password@localhost:5432/event_booking"
    jwt_secret_key: str = "development-only-change-this-secret"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60

    model_config = SettingsConfigDict(
        env_file=Path(__file__).resolve().parents[3] / ".env",
        extra="ignore",
    )

    @model_validator(mode="after")
    def validate_production_secrets(self):
        if self.environment.lower() == "production":
            secret = self.jwt_secret_key
            if secret == "development-only-change-this-secret" or len(secret) < 32:
                raise ValueError(
                    "Production requires a unique JWT_SECRET_KEY of at least 32 characters."
                )
            if "replace-with" in secret.lower() or "change-this" in secret.lower():
                raise ValueError("Production JWT_SECRET_KEY must not be a placeholder.")
        return self


settings = Settings()
