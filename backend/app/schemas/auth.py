"""Banking System — Authentication Schemas."""

from pydantic import BaseModel, EmailStr, Field

class LoginRequest(BaseModel):
    """Schema for user login credentials."""
    email: EmailStr = Field(..., description="The user's registered email address.")
    password: str = Field(..., description="The user's cleartext password.")

class ATMLoginRequest(BaseModel):
    """Schema for ATM card login credentials."""
    card_number: str = Field(..., description="The 16-digit debit/credit card number.")
    pin: str = Field(..., description="The 4-digit card PIN.")

class TokenResponse(BaseModel):
    """Schema for JWT token response."""
    access_token: str = Field(..., description="The JWT access token string.")
    token_type: str = Field("bearer", description="The type of token, typically 'bearer'.")

class ChangePasswordRequest(BaseModel):
    """Schema for changing a user password."""
    old_password: str = Field(..., description="The user's current cleartext password.")
    new_password: str = Field(..., description="The user's new cleartext password.", min_length=8)
