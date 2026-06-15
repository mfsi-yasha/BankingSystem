"""Banking System — User Schemas."""

from typing import Optional
from datetime import datetime
from pydantic import BaseModel, ConfigDict, EmailStr, Field

class UserCreate(BaseModel):
    """Schema for creating a new user."""
    email: EmailStr = Field(..., description="The user's registered email address.")
    password: str = Field(..., description="The user's cleartext password.", min_length=8)
    role: str = Field("CUSTOMER", description="The user's role: 'CUSTOMER' or 'EMPLOYEE'.")

class CustomerProfileCreate(BaseModel):
    """Schema for creating a new customer profile."""
    full_name: str = Field(..., description="The customer's full name.")
    phone: Optional[str] = Field(None, description="The customer's phone number.")
    address: Optional[str] = Field(None, description="The customer's physical address.")
    kyc_status: str = Field("PENDING", description="The customer's KYC status.")

class EmployeeProfileCreate(BaseModel):
    """Schema for creating a new employee profile."""
    full_name: str = Field(..., description="The employee's full name.")
    phone: Optional[str] = Field(None, description="The employee's phone number.")
    department: str = Field(..., description="The employee's department.")

class UserResponse(BaseModel):
    """Schema for user data response."""
    id: int
    email: EmailStr
    role: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

class CustomerProfileResponse(BaseModel):
    """Schema for customer profile response."""
    id: int
    user_id: int
    full_name: str
    phone: Optional[str]
    address: Optional[str]
    kyc_status: str
    email: Optional[str] = None
    account_number: Optional[str] = None
    card_number: Optional[str] = None
    pin: Optional[str] = None
    cvv: Optional[str] = None
    
    model_config = ConfigDict(from_attributes=True)
