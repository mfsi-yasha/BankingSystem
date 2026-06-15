"""Banking System — Application Settings."""

from urllib.parse import quote_plus

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class DatabaseSettings(BaseSettings):
    """PostgreSQL connection parameters."""

    model_config = SettingsConfigDict(
        env_prefix="POSTGRES_",
        env_file=(".env", "../.env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    user: str = Field(...)
    password: str = Field(...)
    host: str = Field(...)
    port: int = Field(...)
    db: str = Field(...)

    @property
    def async_url(self) -> str:
        pwd = quote_plus(self.password)
        return f"postgresql+asyncpg://{self.user}:{pwd}@{self.host}:{self.port}/{self.db}"

    @property
    def sync_url(self) -> str:
        pwd = quote_plus(self.password)
        return f"postgresql+psycopg2://{self.user}:{pwd}@{self.host}:{self.port}/{self.db}"


class RedisSettings(BaseSettings):
    """Redis connection parameters."""

    model_config = SettingsConfigDict(
        env_prefix="REDIS_",
        env_file=(".env", "../.env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    password: str = Field(...)
    host: str = Field(...)
    port: int = Field(...)
    db: int = Field(...)

    @property
    def url(self) -> str:
        pwd = quote_plus(self.password)
        return f"redis://:{pwd}@{self.host}:{self.port}/{self.db}"


class Settings(BaseSettings):
    """Root application settings."""

    model_config = SettingsConfigDict(
        env_file=(".env", "../.env"),
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # General
    app_env: str = Field(...)
    app_secret_key: str = Field(..., min_length=32)

    # Server
    cors_origins: str = Field(...)
    log_level: str = Field(...)

    # Seed Data
    employee_email: str = Field(...)
    employee_password: str = Field(...)

    # Services
    database: DatabaseSettings = DatabaseSettings()
    redis: RedisSettings = RedisSettings()

    @field_validator("app_secret_key")
    @classmethod
    def validate_secret_key(cls, v: str) -> str:
        if "CHANGE_ME" in v:
            raise ValueError("APP_SECRET_KEY must be changed from the default placeholder.")
        return v

    @property
    def cors_origins_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


def get_settings() -> Settings:
    return settings


settings = Settings()
