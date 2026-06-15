"""Banking System — Repositories."""

from typing import Generic, TypeVar, Type, Optional, Sequence
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.database import Base
from app.models import (
    User, Customer, Employee, Account, ATM, Card, Transaction, LoginSession
)
from app.utils.security import hash_secret, verify_secret

ModelType = TypeVar("ModelType", bound=Base)


class BaseRepository(Generic[ModelType]):
    """Abstract base repository for generic CRUD operations."""

    def __init__(self, model: Type[ModelType], session: AsyncSession):
        self.model = model
        self.session = session

    async def get_by_id(self, id: int) -> Optional[ModelType]:
        """Fetch a single record by its primary key ID."""
        result = await self.session.execute(
            select(self.model).filter(self.model.id == id)
        )
        return result.scalars().first()

    async def get_all(self, skip: int = 0, limit: int = 100) -> Sequence[ModelType]:
        """Fetch all records with optional pagination."""
        result = await self.session.execute(
            select(self.model).offset(skip).limit(limit)
        )
        return result.scalars().all()

    async def create(self, obj_in: dict) -> ModelType:
        """Create and persist a new record."""
        db_obj = self.model(**obj_in)
        self.session.add(db_obj)
        await self.session.commit()
        await self.session.refresh(db_obj)
        return db_obj

    async def update(self, db_obj: ModelType, obj_in: dict) -> ModelType:
        """Update an existing record with new data."""
        for field, value in obj_in.items():
            setattr(db_obj, field, value)
        self.session.add(db_obj)
        await self.session.commit()
        await self.session.refresh(db_obj)
        return db_obj

    async def delete(self, id: int) -> bool:
        """Delete a record by its primary key ID."""
        obj = await self.get_by_id(id)
        if obj:
            await self.session.delete(obj)
            await self.session.commit()
            return True
        return False


class UserRepository(BaseRepository[User]):
    """Repository for managing User entities and credentials."""
    def __init__(self, session: AsyncSession):
        super().__init__(User, session)

    async def get_by_email(self, email: str) -> Optional[User]:
        """Retrieve a User by their email address."""
        result = await self.session.execute(select(User).filter(User.email == email))
        return result.scalars().first()

    async def create(self, obj_in: dict) -> User:
        """Create a new User, automatically hashing their plain-text password."""
        if "password" in obj_in:
            obj_in["password_hash"] = hash_secret(obj_in.pop("password"))
        return await super().create(obj_in)

    async def update(self, db_obj: User, obj_in: dict) -> User:
        """Update a User, automatically hashing their plain-text password if provided."""
        if "password" in obj_in:
            obj_in["password_hash"] = hash_secret(obj_in.pop("password"))
        return await super().update(db_obj, obj_in)

    def verify_password(self, user: User, plain_password: str) -> bool:
        """Validate a cleartext password against the user's hash."""
        return verify_secret(plain_password, user.password_hash)


class CustomerRepository(BaseRepository[Customer]):
    """Repository for managing Customer profiles."""
    def __init__(self, session: AsyncSession):
        super().__init__(Customer, session)

    async def get_by_user_id(self, user_id: int) -> Optional[Customer]:
        """Fetch a customer profile with eagerly loaded user data."""
        from sqlalchemy.orm import joinedload
        result = await self.session.execute(
            select(Customer).options(joinedload(Customer.user)).filter(Customer.user_id == user_id)
        )
        return result.scalars().first()


class EmployeeRepository(BaseRepository[Employee]):
    """Repository for managing Employee profiles."""
    def __init__(self, session: AsyncSession):
        super().__init__(Employee, session)


class AccountRepository(BaseRepository[Account]):
    """Repository for managing financial Accounts."""
    def __init__(self, session: AsyncSession):
        super().__init__(Account, session)

    async def get_by_account_number(self, account_number: str) -> Optional[Account]:
        """Retrieve an Account by its unique account number."""
        result = await self.session.execute(
            select(Account).filter(Account.account_number == account_number)
        )
        return result.scalars().first()

    async def get_by_customer_id(self, customer_id: int) -> Sequence[Account]:
        """Retrieve all accounts belonging to a customer."""
        result = await self.session.execute(
            select(Account).filter(Account.customer_id == customer_id)
        )
        return result.scalars().all()


class ATMRepository(BaseRepository[ATM]):
    """Repository for managing ATM machines."""
    def __init__(self, session: AsyncSession):
        super().__init__(ATM, session)

    async def get_by_machine_id(self, machine_id: str) -> Optional[ATM]:
        """Retrieve an ATM by its unique machine ID."""
        result = await self.session.execute(select(ATM).filter(ATM.machine_id == machine_id))
        return result.scalars().first()


class CardRepository(BaseRepository[Card]):
    """Repository for managing Cards and their secure credentials."""
    def __init__(self, session: AsyncSession):
        super().__init__(Card, session)

    async def get_by_card_number(self, card_number: str) -> Optional[Card]:
        """Retrieve a Card by its unique card number."""
        result = await self.session.execute(select(Card).filter(Card.card_number == card_number))
        return result.scalars().first()

    async def create(self, obj_in: dict) -> Card:
        """Create a new Card, automatically hashing the plain-text PIN and CVV."""
        if "pin" in obj_in:
            obj_in["pin_hash"] = hash_secret(obj_in.pop("pin"))
        if "cvv" in obj_in:
            obj_in["cvv_hash"] = hash_secret(obj_in.pop("cvv"))
        return await super().create(obj_in)

    async def update(self, db_obj: Card, obj_in: dict) -> Card:
        """Update a Card, automatically hashing the plain-text PIN and CVV if provided."""
        if "pin" in obj_in:
            obj_in["pin_hash"] = hash_secret(obj_in.pop("pin"))
        if "cvv" in obj_in:
            obj_in["cvv_hash"] = hash_secret(obj_in.pop("cvv"))
        return await super().update(db_obj, obj_in)

    def verify_pin(self, card: Card, plain_pin: str) -> bool:
        """Validate a cleartext PIN against the card's hash."""
        return verify_secret(plain_pin, card.pin_hash)

    def verify_cvv(self, card: Card, plain_cvv: str) -> bool:
        """Validate a cleartext CVV against the card's hash."""
        return verify_secret(plain_cvv, card.cvv_hash)


class TransactionRepository(BaseRepository[Transaction]):
    """Repository for logging and querying Transactions."""
    def __init__(self, session: AsyncSession):
        super().__init__(Transaction, session)

    async def get_by_account_id(self, account_id: int, skip: int = 0, limit: int = 100) -> Sequence[Transaction]:
        """Retrieve transactions where the account is sender or receiver."""
        from sqlalchemy import or_
        result = await self.session.execute(
            select(Transaction).filter(
                or_(
                    Transaction.from_account_id == account_id,
                    Transaction.to_account_id == account_id
                )
            ).order_by(Transaction.timestamp.desc()).offset(skip).limit(limit)
        )
        return result.scalars().all()


class LoginSessionRepository(BaseRepository[LoginSession]):
    """Repository for tracking user Login Sessions."""
    def __init__(self, session: AsyncSession):
        super().__init__(LoginSession, session)
