"""Banking System — ATM Service."""

from typing import Sequence
from decimal import Decimal
from sqlalchemy.ext.asyncio import AsyncSession
from app.repositories import ATMRepository, CardRepository, AccountRepository, TransactionRepository
from app.models import ATM, Card, Account, Transaction
from app.exceptions import ValidationError, NotFoundError

class ATMService:
    """Service for handling ATM cash operations."""
    def __init__(self, session: AsyncSession):
        self.session = session
        self.atm_repo = ATMRepository(session)
        self.card_repo = CardRepository(session)
        self.account_repo = AccountRepository(session)
        self.tx_repo = TransactionRepository(session)

    async def _get_atm_and_card(self, atm_id: int, card_id: int) -> tuple[ATM, Card, Account]:
        """Helper to validate ATM and Card before operations."""
        atm = await self.atm_repo.get_by_id(atm_id)
        if not atm:
            raise NotFoundError(detail="ATM not found.")
        if atm.status != "ACTIVE":
            raise ValidationError(detail="ATM is currently out of service.")

        card = await self.card_repo.get_by_id(card_id)
        if not card or card.status != "ACTIVE":
            raise NotFoundError(detail="Card is invalid or inactive.")

        account = await self.account_repo.get_by_id(card.account_id)
        if not account:
            raise NotFoundError(detail="Account linked to card not found.")
            
        return atm, card, account

    async def change_card_pin(self, card_id: int, old_pin: str, new_pin: str) -> None:
        """Change the PIN of an ATM card."""
        card = await self.card_repo.get_by_id(card_id)
        if not card:
            raise NotFoundError(detail="Card not found.")
            
        if not self.card_repo.verify_pin(card, old_pin):
            from app.exceptions import AuthenticationError
            raise AuthenticationError(detail="Incorrect old PIN.")
            
        await self.card_repo.update(card, {"pin": new_pin})

    async def withdraw_cash(self, atm_id: int, card_id: int, amount: Decimal) -> Transaction:
        """Process a cash withdrawal from an ATM."""
        atm, card, account = await self._get_atm_and_card(atm_id, card_id)

        if atm.cash_balance < amount:
            raise ValidationError(detail="ATM has insufficient cash.")
            
        if account.balance < amount:
            raise ValidationError(detail="Insufficient account balance.")

        # Double-entry: deduct from account, deduct from ATM
        account.balance -= amount
        atm.cash_balance -= amount

        tx = await self.tx_repo.create({
            "from_account_id": account.id,
            "atm_id": atm.id,
            "amount": amount,
            "transaction_type": "WITHDRAWAL",
            "status": "COMPLETED"
        })

        self.session.add(account)
        self.session.add(atm)
        await self.session.commit()
        await self.session.refresh(tx)
        
        return tx

    async def deposit_cash(self, atm_id: int, card_id: int, amount: Decimal) -> Transaction:
        """Process a cash deposit at an ATM."""
        atm, card, account = await self._get_atm_and_card(atm_id, card_id)

        # Double-entry: add to account, add to ATM
        account.balance += amount
        atm.cash_balance += amount

        tx = await self.tx_repo.create({
            "to_account_id": account.id,
            "atm_id": atm.id,
            "amount": amount,
            "transaction_type": "DEPOSIT",
            "status": "COMPLETED"
        })

        self.session.add(account)
        self.session.add(atm)
        await self.session.commit()
        await self.session.refresh(tx)
        
        return tx

    async def get_mini_statement(self, card_id: int) -> Sequence[Transaction]:
        """Fetch the last 10 transactions for the account linked to the card."""
        card = await self.card_repo.get_by_id(card_id)
        if not card:
            raise NotFoundError(detail="Card not found.")

        return await self.tx_repo.get_by_account_id(card.account_id, limit=10)
