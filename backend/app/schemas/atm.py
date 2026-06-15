"""Banking System — ATM Schemas."""

from typing import Optional
from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel, Field, ConfigDict

class ATMCreate(BaseModel):
    """Schema for creating a new ATM machine."""
    machine_id: str = Field(..., description="The unique identifier for the ATM.")
    location: str = Field(..., description="The physical location of the ATM.")
    status: str = Field("ACTIVE", description="The status of the ATM (ACTIVE, MAINTENANCE).")

class ATMResponse(BaseModel):
    """Schema for ATM data response."""
    id: int
    machine_id: str
    location: str
    cash_balance: Decimal
    status: str
    last_serviced: Optional[datetime]

    model_config = ConfigDict(from_attributes=True)

class ATMUpdate(BaseModel):
    """Schema for updating an ATM machine's details or balance."""
    location: Optional[str] = Field(None, description="The physical location of the ATM.")
    status: Optional[str] = Field(None, description="The status of the ATM (ACTIVE, MAINTENANCE).")
    cash_balance: Optional[Decimal] = Field(None, description="Directly update the cash balance (for discrepancy correction).")

class ATMLoadRequest(BaseModel):
    """Schema for loading cash into an ATM."""
    amount: Decimal = Field(..., gt=0, description="The amount of cash to load into the ATM. Must be greater than 0.")

class CashOperationRequest(BaseModel):
    """Schema for ATM cash operations (deposit/withdraw)."""
    amount: Decimal = Field(..., gt=0, description="The amount of cash to deposit or withdraw. Must be positive.")

class ChangePINRequest(BaseModel):
    """Schema for changing an ATM card PIN."""
    old_pin: str = Field(..., description="The current 4-digit card PIN.")
    new_pin: str = Field(..., description="The new 4-digit card PIN.")
