"""Banking System — Employee Tests."""

import pytest
from decimal import Decimal
from unittest.mock import AsyncMock, MagicMock
from app.services.employee_service import EmployeeService
from app.controllers.employee_controller import EmployeeController
from app.schemas.users import UserCreate, CustomerProfileCreate
from app.schemas.atm import ATMCreate, ATMLoadRequest
from app.models import User, Customer, ATM, Account
from app.exceptions import ValidationError, NotFoundError

@pytest.mark.asyncio
async def test_employee_service_create_customer_duplicate():
    """Test creating a customer with an existing email."""
    mock_session = AsyncMock()
    service = EmployeeService(mock_session)
    
    service.user_repo = MagicMock()
    service.user_repo.get_by_email = AsyncMock(return_value=User(id=1, email="test@test.com"))
    
    user_in = UserCreate(email="test@test.com", password="password")
    profile_in = CustomerProfileCreate(full_name="Test User")
    
    with pytest.raises(ValidationError, match="already exists"):
        await service.create_customer(user_in, profile_in)

@pytest.mark.asyncio
async def test_employee_service_create_atm_duplicate():
    """Test creating an ATM with duplicate machine ID."""
    mock_session = AsyncMock()
    service = EmployeeService(mock_session)
    
    service.atm_repo = MagicMock()
    service.atm_repo.get_by_machine_id = AsyncMock(return_value=ATM(id=1, machine_id="ATM01"))
    
    atm_in = ATMCreate(machine_id="ATM01", location="Test Location")
    
    with pytest.raises(ValidationError, match="already exists"):
        await service.create_atm(atm_in)

@pytest.mark.asyncio
async def test_employee_service_load_atm_insufficient_vault():
    """Test loading ATM when vault has insufficient balance."""
    mock_session = AsyncMock()
    service = EmployeeService(mock_session)
    
    service.atm_repo = MagicMock()
    service.atm_repo.get_by_id = AsyncMock(return_value=ATM(id=1, cash_balance=Decimal('0')))
    
    service.account_repo = MagicMock()
    service.account_repo.get_by_account_number = AsyncMock(
        return_value=Account(id=1, balance=Decimal('100.00'), account_type="VAULT")
    )
    
    with pytest.raises(ValidationError, match="Insufficient funds"):
        await service.load_atm_cash(atm_id=1, amount=Decimal('200.00'))

@pytest.mark.asyncio
async def test_employee_controller_register_customer():
    """Test the controller layer for customer registration."""
    mock_session = AsyncMock()
    controller = EmployeeController(session=mock_session)
    
    controller.service = MagicMock()
    mock_customer = Customer(id=1, user_id=1, full_name="Test User", kyc_status="VERIFIED")
    mock_customer.email = "test@test.com"
    mock_customer.account_number = "1234567890"
    mock_customer.card_number = "4111111111111111"
    mock_customer.pin = "1234"
    mock_customer.cvv = "123"
    controller.service.create_customer = AsyncMock(return_value=mock_customer)
    
    user_in = UserCreate(email="test@test.com", password="password")
    profile_in = CustomerProfileCreate(full_name="Test User")
    
    response = await controller.create_new_customer(user_in, profile_in)
    
    assert response.full_name == "Test User"
    assert response.email == "test@test.com"
