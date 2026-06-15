"""Banking System — Authentication Routes."""

from fastapi import APIRouter, Depends, Request
from app.schemas.auth import LoginRequest, TokenResponse, ATMLoginRequest, ChangePasswordRequest
from app.controllers.auth_controller import AuthController
from app.dependencies import get_current_user
from app.models import User

router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post("/login", response_model=TokenResponse, summary="User Login")
async def login(
    request: Request,
    login_req: LoginRequest,
    controller: AuthController = Depends()
):
    """
    Authenticate a user (Employee or Customer) and return a JWT bearer token.
    The payload must contain a valid email and password.
    """
    ip_address = request.client.host if request.client else None
    device_info = request.headers.get("User-Agent")
    return await controller.login_user(login_req, ip_address, device_info)

@router.post("/logout", summary="User Logout")
async def logout(
    request: Request,
    controller: AuthController = Depends(),
    _current_user: User = Depends(get_current_user)
):
    """
    Invalidate the current user's active login session.
    """
    # session_id is injected into request.state in get_current_user dependency
    session_id = getattr(request.state, "session_id", None)
    if session_id:
        await controller.logout_user(session_id)
    return {"message": "Logged out successfully"}

@router.post("/atm/login", response_model=TokenResponse, summary="ATM Card Login")
async def atm_login(
    request: ATMLoginRequest,
    controller: AuthController = Depends()
):
    """
    Authenticate a card at an ATM using a 16-digit card number and a 4-digit PIN.
    Returns a short-lived JWT token specifically for ATM operations.
    """
    return await controller.login_atm(request)

@router.put("/password", summary="Change User Password")
async def change_password(
    request: ChangePasswordRequest,
    controller: AuthController = Depends(),
    current_user: User = Depends(get_current_user)
):
    """
    Change the current logged-in user's password.
    Requires an active session token.
    """
    return await controller.change_password(current_user.id, request)
