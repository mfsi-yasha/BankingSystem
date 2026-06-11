"""Banking System — FastAPI Application Entry Point."""

from contextlib import asynccontextmanager
from typing import AsyncIterator

from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config.logging import get_logger, setup_logging
from app.config.settings import Settings, settings
from app.dependencies import get_settings
from app.exceptions import register_exception_handlers

setup_logging(log_level=settings.log_level, app_env=settings.app_env)
logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Handle application startup and shutdown events."""
    logger.info(
        f"Application starting (env: {settings.app_env}, db: {settings.database.host}, redis: {settings.redis.host})"
    )
    # TODO: Initialise DB and Redis connections
    yield
    logger.info("Application shutting down.")
    # TODO: Close DB and Redis connections


app = FastAPI(
    title="Banking System API",
    description="Production-grade banking microservice backend.",
    version="0.1.0",
    root_path="/api",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

register_exception_handlers(app)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health", tags=["Health"])
async def health_check(
    current_settings: Settings = Depends(get_settings),
) -> dict:
    """Structured health probe used by Docker and the load balancer."""
    # TODO: Replace with real service pings
    checks = {
        "postgres": "not_connected",
        "redis": "not_connected",
    }

    all_up = all(v == "up" for v in checks.values())
    status = "healthy" if all_up else "degraded"

    return {
        "status": status,
        "service": "backend_api",
        "version": "0.1.0",
        "environment": current_settings.app_env,
        "checks": checks,
    }


@app.get("/", tags=["Root"])
async def root():
    """API root — returns basic service information."""
    return {
        "service": "Banking System API",
        "version": "0.1.0",
        "docs": "/api/docs",
    }
