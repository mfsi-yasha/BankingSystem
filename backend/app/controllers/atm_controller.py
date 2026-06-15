"""Banking System — ATM Controller."""

from typing import List
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db_session
from app.schemas.accounts import TransactionResponse
from app.schemas.atm import CashOperationRequest, ChangePINRequest
from app.services.atm_service import ATMService

class ATMController:
    """Controller for processing ATM requests."""
    def __init__(self, session: AsyncSession = Depends(get_db_session)):
        self.service = ATMService(session)

    async def withdraw(self, atm_id: int, card_id: int, request: CashOperationRequest) -> TransactionResponse:
        """Handles ATM cash withdrawal logic."""
        tx = await self.service.withdraw_cash(atm_id, card_id, request.amount)
        return TransactionResponse.model_validate(tx)

    async def deposit(self, atm_id: int, card_id: int, request: CashOperationRequest) -> TransactionResponse:
        """Handles ATM cash deposit logic."""
        tx = await self.service.deposit_cash(atm_id, card_id, request.amount)
        return TransactionResponse.model_validate(tx)

    async def get_statement(self, card_id: int) -> List[TransactionResponse]:
        """Handles fetching the mini-statement for a card."""
        txs = await self.service.get_mini_statement(card_id)
        return [TransactionResponse.model_validate(tx) for tx in txs]

    async def change_pin(self, card_id: int, request: ChangePINRequest) -> dict:
        """Handles PIN change and returns a success message."""
        await self.service.change_card_pin(card_id, request.old_pin, request.new_pin)
        return {"message": "PIN updated successfully."}
