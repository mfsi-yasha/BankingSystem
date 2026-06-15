"""Banking System — Employee Controller."""

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db_session
from typing import List
from app.schemas.users import UserCreate, CustomerProfileCreate, CustomerProfileResponse
from app.schemas.atm import ATMCreate, ATMResponse, ATMLoadRequest, ATMUpdate
from app.services.employee_service import EmployeeService

class EmployeeController:
    """Controller for processing employee requests."""
    def __init__(self, session: AsyncSession = Depends(get_db_session)):
        self.service = EmployeeService(session)

    async def create_new_customer(self, user_in: UserCreate, profile_in: CustomerProfileCreate) -> CustomerProfileResponse:
        """Handles customer creation logic."""
        customer = await self.service.create_customer(user_in, profile_in)
        return CustomerProfileResponse.model_validate(customer)

    async def register_atm(self, atm_in: ATMCreate) -> ATMResponse:
        """Handles ATM registration logic."""
        atm = await self.service.create_atm(atm_in)
        return ATMResponse.model_validate(atm)

    async def load_atm(self, atm_id: int, request: ATMLoadRequest) -> ATMResponse:
        """Handles loading cash into an ATM."""
        atm = await self.service.load_atm_cash(atm_id, request.amount)
        return ATMResponse.model_validate(atm)

    async def get_all_atms(self, skip: int = 0, limit: int = 100) -> List[ATMResponse]:
        """Handles fetching all ATMs."""
        atms = await self.service.list_atms(skip, limit)
        return [ATMResponse.model_validate(atm) for atm in atms]

    async def update_atm(self, atm_id: int, request: ATMUpdate) -> ATMResponse:
        """Handles updating an ATM's details or balance."""
        atm = await self.service.update_atm(atm_id, request)
        return ATMResponse.model_validate(atm)
