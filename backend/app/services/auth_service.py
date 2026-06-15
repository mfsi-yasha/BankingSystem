"""Banking System — Authentication Service."""

from typing import Optional
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from app.repositories import UserRepository, CardRepository, LoginSessionRepository
from app.utils.security import create_access_token
from app.models import User, Card, LoginSession
from app.exceptions import AuthenticationError, NotFoundError

class AuthService:
    """Service for handling authentication logic."""
    def __init__(self, session: AsyncSession):
        self.session = session
        self.user_repo = UserRepository(session)
        self.card_repo = CardRepository(session)
        self.login_session_repo = LoginSessionRepository(session)

    async def authenticate_user(self, email: str, password: str) -> User:
        """Authenticate a user using email and password."""
        user = await self.user_repo.get_by_email(email)
        if not user:
            raise AuthenticationError(detail="Invalid email or password.")
        
        if not self.user_repo.verify_password(user, password):
            raise AuthenticationError(detail="Invalid email or password.")
            
        return user

    async def change_user_password(self, user_id: int, old_password: str, new_password: str) -> None:
        """Change a user's password if the old password matches."""
        user = await self.user_repo.get_by_id(user_id)
        if not user:
            raise NotFoundError(detail="User not found.")
            
        if not self.user_repo.verify_password(user, old_password):
            raise AuthenticationError(detail="Incorrect old password.")
            
        await self.user_repo.update(user, {"password": new_password})

    async def authenticate_atm(self, card_number: str, pin: str) -> Card:
        """Authenticate a card at an ATM using card number and PIN."""
        card = await self.card_repo.get_by_card_number(card_number)
        
        if not card:
            raise AuthenticationError(detail="Invalid card number or PIN.")
            
        if not self.card_repo.verify_pin(card, pin):
            raise AuthenticationError(detail="Invalid card number or PIN.")
            
        if card.status != "ACTIVE":
            raise AuthenticationError(detail="Card is not active.")
            
        return card

    async def create_login_session(self, user_id: int, ip_address: str, device_info: str) -> LoginSession:
        """Create a new login session record."""
        return await self.login_session_repo.create({
            "user_id": user_id,
            "ip_address": ip_address,
            "device_info": device_info
        })
        
    async def logout_session(self, session_id: int) -> None:
        """Invalidate an active session."""
        login_session = await self.login_session_repo.get_by_id(session_id)
        if login_session and not login_session.logout_time:
            login_session.logout_time = datetime.utcnow()
            self.session.add(login_session)
            await self.session.commit()

    def create_user_token(self, user: User, session_id: int, secret_key: str) -> str:
        """Generate a JWT token for an authenticated user, embedded with DB session_id."""
        payload = {
            "sub": str(user.id),
            "role": user.role,
            "session_id": str(session_id)
        }
        return create_access_token(data=payload, secret_key=secret_key)
        
    def create_atm_token(self, card: Card, secret_key: str) -> str:
        """Generate a JWT token for an authenticated ATM session."""
        payload = {
            "sub": str(card.id),
            "role": "ATM_CARD",
            "account_id": card.account_id
        }
        # ATM tokens should be short-lived, handled by create_access_token default (15m)
        return create_access_token(data=payload, secret_key=secret_key)
