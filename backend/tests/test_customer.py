"""Banking System — Customer Tests."""

import pytest
from decimal import Decimal
from unittest.mock import AsyncMock, MagicMock
from app.services.customer_service import CustomerService
from app.controllers.customer_controller import CustomerController
from app.schemas.accounts import TransferRequest
from app.models import Customer, Account, Transaction, User
from app.exceptions import ValidationError, NotFoundError
from datetime import datetime, timezone

@pytest.mark.asyncio
async def test_customer_service_transfer_same_account():
    """Test transferring money to the same account."""
    mock_session = AsyncMock()
    service = CustomerService(mock_session)
    
    service.customer_repo = MagicMock()
    mock_customer = Customer(id=1)
    mock_customer.user = User(email="test@bank.com")
    service.customer_repo.get_by_user_id = AsyncMock(return_value=mock_customer)
    
    service.account_repo = MagicMock()
    service.account_repo.get_by_id = AsyncMock(return_value=Account(id=1, customer_id=1, account_number="ACC_1"))
    service.account_repo.get_by_account_number = AsyncMock(return_value=Account(id=1, customer_id=1, account_number="ACC_1"))
    
    request = TransferRequest(to_account_number="ACC_1", amount=Decimal('100.00'))
    with pytest.raises(ValidationError, match="Cannot transfer to the same account"):
        await service.transfer_money(user_id=1, from_account_id=1, request=request)

@pytest.mark.asyncio
async def test_customer_service_transfer_insufficient_funds():
    """Test transferring money with insufficient balance."""
    mock_session = AsyncMock()
    service = CustomerService(mock_session)
    
    service.customer_repo = MagicMock()
    mock_customer = Customer(id=1)
    mock_customer.user = User(email="test@bank.com")
    service.customer_repo.get_by_user_id = AsyncMock(return_value=mock_customer)
    
    service.account_repo = MagicMock()
    # Source account has only 50
    mock_source = Account(id=1, customer_id=1, account_number="ACC_1", balance=Decimal('50.00'))
    mock_dest = Account(id=2, customer_id=2, account_number="ACC_2", balance=Decimal('0.00'))
    
    # Mock return values based on the argument
    async def get_by_acc(acc_num):
        if acc_num == "ACC_2": return mock_dest
        return None
        
    service.account_repo.get_by_id = AsyncMock(return_value=mock_source)
    service.account_repo.get_by_account_number.side_effect = get_by_acc
    
    request = TransferRequest(to_account_number="ACC_2", amount=Decimal('100.00'))
    with pytest.raises(ValidationError, match="Insufficient funds"):
        await service.transfer_money(user_id=1, from_account_id=1, request=request)

@pytest.mark.asyncio
async def test_customer_service_transfer_success():
    """Test successful money transfer."""
    mock_session = AsyncMock()
    mock_session.add = MagicMock()
    service = CustomerService(mock_session)
    
    service.customer_repo = MagicMock()
    mock_customer = Customer(id=1)
    mock_customer.user = User(email="test@bank.com")
    service.customer_repo.get_by_user_id = AsyncMock(return_value=mock_customer)
    
    service.account_repo = MagicMock()
    mock_source = Account(id=1, customer_id=1, account_number="ACC_1", balance=Decimal('200.00'))
    mock_dest = Account(id=2, customer_id=2, account_number="ACC_2", balance=Decimal('0.00'))
    
    async def get_by_acc(acc_num):
        if acc_num == "ACC_2": return mock_dest
        return None
        
    service.account_repo.get_by_id = AsyncMock(return_value=mock_source)
    service.account_repo.get_by_account_number.side_effect = get_by_acc
    service.tx_repo = MagicMock()
    service.tx_repo.create = AsyncMock(return_value=Transaction(id=1, amount=Decimal('100.00')))
    
    request = TransferRequest(to_account_number="ACC_2", amount=Decimal('100.00'))
    tx = await service.transfer_money(user_id=1, from_account_id=1, request=request)
    
    # Verify balance was updated
    assert mock_source.balance == Decimal('100.00')
    assert mock_dest.balance == Decimal('100.00')
    assert tx.id == 1

@pytest.mark.asyncio
async def test_customer_controller_transfer():
    """Test the controller layer for transfer."""
    mock_session = AsyncMock()
    controller = CustomerController(session=mock_session)
    
    controller.service = MagicMock()
    mock_tx = Transaction(
        id=1, 
        amount=Decimal('100.00'), 
        transaction_type="TRANSFER",
        status="COMPLETED",
        timestamp=datetime.now(timezone.utc)
    )
    controller.service.transfer_money = AsyncMock(return_value=mock_tx)
    
    request = TransferRequest(
        to_account_number="ACC_2",
        amount=Decimal('100.00')
    )
    
    # customer_id is 1
    response = await controller.perform_transfer(user_id=1, account_id=1, request=request)
    assert response.amount == Decimal('100.00')
