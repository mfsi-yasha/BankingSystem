"""Banking System — Customer Controller."""

from typing import List
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db_session
from app.schemas.accounts import AccountResponse, TransactionResponse, TransferRequest
from app.services.customer_service import CustomerService

class CustomerController:
    """Controller for processing customer requests."""
    def __init__(self, session: AsyncSession = Depends(get_db_session)):
        self.service = CustomerService(session)

    async def view_accounts(self, user_id: int) -> List[AccountResponse]:
        """Handles viewing customer accounts."""
        accounts = await self.service.get_account_details(user_id)
        return [AccountResponse.model_validate(acc) for acc in accounts]

    async def perform_transfer(self, user_id: int, account_id: int, request: TransferRequest) -> TransactionResponse:
        """Handles money transfer request."""
        tx = await self.service.transfer_money(user_id, account_id, request)
        return TransactionResponse.model_validate(tx)

    async def view_transactions(self, user_id: int, account_id: int, skip: int = 0, limit: int = 100) -> List[TransactionResponse]:
        """Handles viewing transaction history."""
        txs = await self.service.get_transaction_history(user_id, account_id, skip, limit)
        return [TransactionResponse.model_validate(tx) for tx in txs]
