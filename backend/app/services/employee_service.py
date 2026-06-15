"""Banking System — Employee Service."""

from decimal import Decimal
import random
from datetime import datetime, timedelta, timezone
from sqlalchemy.ext.asyncio import AsyncSession
from app.repositories import UserRepository, CustomerRepository, ATMRepository, AccountRepository, TransactionRepository, CardRepository
from app.models import Customer, ATM, Account
from app.utils.security import hash_secret
from app.schemas.users import UserCreate, CustomerProfileCreate
from app.schemas.atm import ATMCreate, ATMUpdate
from app.exceptions import ValidationError, NotFoundError

class EmployeeService:
    """Service for handling employee-specific operations."""
    def __init__(self, session: AsyncSession):
        self.session = session
        self.user_repo = UserRepository(session)
        self.customer_repo = CustomerRepository(session)
        self.atm_repo = ATMRepository(session)
        self.account_repo = AccountRepository(session)
        self.tx_repo = TransactionRepository(session)
        self.card_repo = CardRepository(session)

    async def create_customer(self, user_in: UserCreate, profile_in: CustomerProfileCreate) -> Customer:
        """Create a new customer user and profile."""
        # 1. Create User
        existing_user = await self.user_repo.get_by_email(user_in.email)
        if existing_user:
            raise ValidationError(detail="User with this email already exists.")
            
        user = await self.user_repo.create({
            "email": user_in.email,
            "password": user_in.password,
            "role": "CUSTOMER"
        })
        
        # 2. Create Customer Profile
        customer = await self.customer_repo.create({
            "user_id": user.id,
            "full_name": profile_in.full_name,
            "phone": profile_in.phone,
            "address": profile_in.address,
            "kyc_status": profile_in.kyc_status
        })
        
        # 3. Create Default Account
        account_number = str(random.randint(1000000000, 9999999999))
        account = await self.account_repo.create({
            "customer_id": customer.id,
            "account_number": account_number,
            "account_type": "SAVINGS",
            "balance": Decimal('0.00')
        })
        
        # 4. Create Default ATM Card
        card_number = str(random.randint(4000000000000000, 4999999999999999))
        pin = f"{random.randint(0, 9999):04d}"
        cvv = f"{random.randint(0, 999):03d}"
        
        card = await self.card_repo.create({
            "account_id": account.id,
            "card_number": card_number,
            "pin_hash": hash_secret(pin),
            "cvv_hash": hash_secret(cvv),
            "expiration_date": datetime.now(timezone.utc) + timedelta(days=365*4),
            "status": "ACTIVE"
        })
        
        # Attach extras for response
        customer.email = user.email
        customer.account_number = account_number
        customer.card_number = card_number
        customer.pin = pin
        customer.cvv = cvv
        return customer

    async def create_atm(self, atm_in: ATMCreate) -> ATM:
        """Register a new ATM machine."""
        existing = await self.atm_repo.get_by_machine_id(atm_in.machine_id)
        if existing:
            raise ValidationError(detail="ATM with this machine ID already exists.")
            
        atm = await self.atm_repo.create({
            "machine_id": atm_in.machine_id,
            "location": atm_in.location,
            "status": atm_in.status,
            "cash_balance": Decimal('0.00')
        })
        return atm

    async def load_atm_cash(self, atm_id: int, amount: Decimal) -> ATM:
        """Load cash into an ATM from the MASTER_VAULT."""
        # 1. Fetch ATM
        atm = await self.atm_repo.get_by_id(atm_id)
        if not atm:
            raise NotFoundError(detail="ATM not found.")
            
        # 2. Fetch MASTER_VAULT account
        vault_account = await self.account_repo.get_by_account_number("MASTER_VAULT")
        if not vault_account:
            raise NotFoundError(detail="MASTER_VAULT account not found.")
            
        # 3. Check funds
        if vault_account.balance < amount:
            raise ValidationError(detail="Insufficient funds in MASTER_VAULT.")
            
        # 4. Perform double-entry bookkeeping (Atomicity is guaranteed by session commit in repo/controller)
        vault_account.balance -= amount
        atm.cash_balance += amount
        
        # 5. Log Transaction
        await self.tx_repo.create({
            "from_account_id": vault_account.id,
            "atm_id": atm.id,
            "amount": amount,
            "transaction_type": "ATM_LOAD",
            "status": "COMPLETED"
        })
        
        # 6. Save changes
        self.session.add(vault_account)
        self.session.add(atm)
        await self.session.commit()
        await self.session.refresh(atm)
        
        return atm

    async def list_atms(self, skip: int = 0, limit: int = 100):
        """Fetch a list of all ATMs."""
        return await self.atm_repo.get_all(skip=skip, limit=limit)

    async def update_atm(self, atm_id: int, update_data: ATMUpdate) -> ATM:
        """Update ATM details or manually override cash balance."""
        atm = await self.atm_repo.get_by_id(atm_id)
        if not atm:
            raise NotFoundError(detail="ATM not found.")
            
        update_dict = update_data.model_dump(exclude_unset=True)
        return await self.atm_repo.update(atm, update_dict)
