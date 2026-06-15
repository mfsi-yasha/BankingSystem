"""Banking System — Dependency Injection."""

from collections.abc import AsyncGenerator
from typing import Any, Optional

from fastapi import Depends, HTTPException, status, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import jwt

from app.config.settings import Settings, get_settings as _get_settings
from app.utils.security import verify_token
from app.models import User, Card, LoginSession
from app.repositories import UserRepository, CardRepository, LoginSessionRepository
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db_session

security = HTTPBearer()


async def get_settings() -> Settings:
    """Inject the application settings into any route or dependency."""
    return _get_settings()


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """Inject a database session."""
    async for session in get_db_session():
        yield session

async def get_current_user(
    request: Request,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    session: AsyncSession = Depends(get_db_session),
    settings: Settings = Depends(get_settings)
) -> User:
    """Validate JWT token and return the current authenticated User."""
    try:
        payload = verify_token(credentials.credentials, settings.app_secret_key)
        user_id: str = payload.get("sub")
        session_id: str = payload.get("session_id")
        if user_id is None or session_id is None:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token payload.")
    except jwt.PyJWTError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Could not validate credentials.")
    
    # Check if session is valid
    login_repo = LoginSessionRepository(session)
    login_session = await login_repo.get_by_id(int(session_id))
    if not login_session or login_session.logout_time is not None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Session expired or invalid.")
    
    # Inject session_id to request state for logout endpoint
    request.state.session_id = login_session.id
    
    user_repo = UserRepository(session)
    user = await user_repo.get_by_id(int(user_id))
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found.")
    return user

class RequireRole:
    """Dependency class to enforce RBAC based on user role."""
    def __init__(self, allowed_roles: list[str]):
        self.allowed_roles = allowed_roles

    def __call__(self, current_user: User = Depends(get_current_user)) -> User:
        if current_user.role not in self.allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Operation not permitted. Required roles: {self.allowed_roles}"
            )
        return current_user

async def get_current_card(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    session: AsyncSession = Depends(get_db_session),
    settings: Settings = Depends(get_settings)
) -> Card:
    """Validate ATM JWT token and return the active Card."""
    try:
        payload = verify_token(credentials.credentials, settings.app_secret_key)
        card_id: str = payload.get("sub")
        role: str = payload.get("role")
        if card_id is None or role != "ATM_CARD":
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid ATM token.")
    except jwt.PyJWTError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Could not validate credentials.")
    
    card_repo = CardRepository(session)
    card = await card_repo.get_by_id(int(card_id))
    if not card or card.status != "ACTIVE":
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Card inactive or not found.")
    return card



async def get_redis() -> AsyncGenerator[Any, None]:
    """Inject a Redis client."""
    # TODO
    yield None
