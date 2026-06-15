"""Banking System — Customer Service."""

from typing import List, Sequence
from decimal import Decimal
from sqlalchemy.ext.asyncio import AsyncSession
from app.repositories import CustomerRepository, AccountRepository, TransactionRepository
from app.models import Customer, Account, Transaction
from app.schemas.accounts import TransferRequest
from app.exceptions import ValidationError, NotFoundError

class CustomerService:
    """Service for handling customer-specific operations."""
    def __init__(self, session: AsyncSession):
        self.session = session
        self.customer_repo = CustomerRepository(session)
        self.account_repo = AccountRepository(session)
        self.tx_repo = TransactionRepository(session)

    async def get_customer_by_user_id(self, user_id: int) -> Customer:
        """Fetch a customer profile by their associated user ID."""
        customer = await self.customer_repo.get_by_user_id(user_id)
        if not customer:
            raise NotFoundError(detail="Customer profile not found.")
        customer.email = customer.user.email
        return customer

    async def get_account_details(self, user_id: int) -> Sequence[Account]:
        """Get all accounts for a given user."""
        customer = await self.get_customer_by_user_id(user_id)
        return await self.account_repo.get_by_customer_id(customer.id)

    async def transfer_money(self, user_id: int, from_account_id: int, request: TransferRequest) -> Transaction:
        """Execute a secure, atomic transfer between two accounts."""
        customer = await self.get_customer_by_user_id(user_id)
        
        # 1. Fetch source account and verify ownership
        from_account = await self.account_repo.get_by_id(from_account_id)
        if not from_account or from_account.customer_id != customer.id:
            raise NotFoundError(detail="Source account not found or access denied.")
            
        # 2. Fetch destination account
        to_account = await self.account_repo.get_by_account_number(request.to_account_number)
        if not to_account:
            raise NotFoundError(detail="Destination account not found.")
            
        if from_account.id == to_account.id:
            raise ValidationError(detail="Cannot transfer to the same account.")
            
        # 3. Check sufficient funds
        if from_account.balance < request.amount:
            raise ValidationError(detail="Insufficient funds for transfer.")
            
        # 4. Perform atomic transfer
        from_account.balance -= request.amount
        to_account.balance += request.amount
        
        # 5. Log transaction
        tx = await self.tx_repo.create({
            "from_account_id": from_account.id,
            "to_account_id": to_account.id,
            "amount": request.amount,
            "transaction_type": "TRANSFER",
            "status": "COMPLETED"
        })
        
        self.session.add(from_account)
        self.session.add(to_account)
        await self.session.commit()
        await self.session.refresh(tx)
        
        return tx

    async def get_transaction_history(self, user_id: int, account_id: int, skip: int = 0, limit: int = 100) -> Sequence[Transaction]:
        """Fetch transaction history for a specific account belonging to a user."""
        customer = await self.get_customer_by_user_id(user_id)
        
        account = await self.account_repo.get_by_id(account_id)
        if not account or account.customer_id != customer.id:
            raise NotFoundError(detail="Account not found or access denied.")
            
        # Transactions where this account is either sender or receiver
        return await self.tx_repo.get_by_account_id(account_id, skip=skip, limit=limit)
