"""Banking System — Authentication Controller."""

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db_session
from app.config.settings import Settings
from app.dependencies import get_settings
from app.schemas.auth import LoginRequest, TokenResponse, ATMLoginRequest, ChangePasswordRequest
from app.services.auth_service import AuthService

class AuthController:
    """Controller for processing auth requests and returning formatted responses."""
    def __init__(self, session: AsyncSession = Depends(get_db_session), settings: Settings = Depends(get_settings)):
        self.service = AuthService(session)
        self.settings = settings

    async def login_user(self, request: LoginRequest, ip_address: str = None, device_info: str = None) -> TokenResponse:
        """Handles user login and token generation."""
        user = await self.service.authenticate_user(request.email, request.password)
        session = await self.service.create_login_session(user.id, ip_address or "unknown", device_info or "unknown")
        token = self.service.create_user_token(user, session.id, self.settings.app_secret_key)
        return TokenResponse(access_token=token)

    async def logout_user(self, session_id: int):
        """Handles user logout."""
        await self.service.logout_session(session_id)

    async def change_password(self, user_id: int, request: ChangePasswordRequest) -> dict:
        """Handles password change and returns a success message."""
        await self.service.change_user_password(user_id, request.old_password, request.new_password)
        return {"message": "Password updated successfully."}

    async def login_atm(self, request: ATMLoginRequest) -> TokenResponse:
        """Handles ATM card login and token generation."""
        card = await self.service.authenticate_atm(request.card_number, request.pin)
        token = self.service.create_atm_token(card, self.settings.app_secret_key)
        return TokenResponse(access_token=token)
