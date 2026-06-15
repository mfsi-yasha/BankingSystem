"""Banking System — Account Schemas."""

from typing import Optional
from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel, Field, ConfigDict

class AccountResponse(BaseModel):
    """Schema for account data response."""
    id: int
    customer_id: int
    account_number: str
    balance: Decimal
    account_type: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

class TransactionResponse(BaseModel):
    """Schema for transaction data response."""
    id: int
    from_account_id: Optional[int]
    to_account_id: Optional[int]
    atm_id: Optional[int]
    amount: Decimal
    transaction_type: str
    status: str
    timestamp: datetime

    model_config = ConfigDict(from_attributes=True)

class TransferRequest(BaseModel):
    """Schema for initiating a transfer."""
    to_account_number: str = Field(..., description="The account number of the recipient.")
    amount: Decimal = Field(..., gt=0, description="The amount to transfer. Must be greater than 0.")
