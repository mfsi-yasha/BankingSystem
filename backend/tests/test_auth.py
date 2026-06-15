"""Banking System — Auth Tests."""

import pytest
from unittest.mock import AsyncMock, MagicMock
from app.services.auth_service import AuthService
from app.controllers.auth_controller import AuthController
from app.schemas.auth import LoginRequest, ATMLoginRequest
from app.models import User, LoginSession, Card
from app.exceptions import AuthenticationError

@pytest.mark.asyncio
async def test_auth_service_invalid_user():
    """Test that auth service raises AuthenticationError for invalid user."""
    mock_session = AsyncMock()
    service = AuthService(mock_session)
    
    # Mock user_repo.get_by_email to return None
    service.user_repo = MagicMock()
    service.user_repo.get_by_email = AsyncMock(return_value=None)
    
    with pytest.raises(AuthenticationError):
        await service.authenticate_user("fake@email.com", "password123")

@pytest.mark.asyncio
async def test_auth_controller_login():
    """Test that auth controller returns a token."""
    mock_session = AsyncMock()
    mock_settings = MagicMock()
    mock_settings.app_secret_key = "secret_key"
    
    controller = AuthController(session=mock_session, settings=mock_settings)
    
    # Mock the service
    controller.service = MagicMock()
    
    mock_user = User(id=1, email="test@bank.com", role="EMPLOYEE")
    mock_login_session = LoginSession(id=123)
    controller.service.authenticate_user = AsyncMock(return_value=mock_user)
    controller.service.create_login_session = AsyncMock(return_value=mock_login_session)
    controller.service.create_user_token = MagicMock(return_value="fake_jwt_token")
    
    request = LoginRequest(email="test@bank.com", password="password")
    response = await controller.login_user(request)
    
    assert response.access_token == "fake_jwt_token"
    assert response.token_type == "bearer"

@pytest.mark.asyncio
async def test_auth_service_inactive_card():
    """Test that auth service raises AuthenticationError for inactive card."""
    mock_session = AsyncMock()
    service = AuthService(mock_session)
    
    service.card_repo = MagicMock()
    mock_card = Card(id=1, card_number="1234567890123456", status="INACTIVE")
    service.card_repo.get_by_card_number = AsyncMock(return_value=mock_card)
    service.card_repo.verify_pin = MagicMock(return_value=True)
    
    with pytest.raises(AuthenticationError, match="not active"):
        await service.authenticate_atm("1234567890123456", "1234")

@pytest.mark.asyncio
async def test_auth_controller_logout():
    """Test that auth controller logs out user successfully."""
    mock_session = AsyncMock()
    mock_settings = MagicMock()
    controller = AuthController(session=mock_session, settings=mock_settings)
    
    controller.service = MagicMock()
    controller.service.logout_session = AsyncMock()
    
    await controller.logout_user(session_id=123)
    controller.service.logout_session.assert_called_once_with(123)

