"""Banking System — ATM Tests."""

import pytest
from decimal import Decimal
from unittest.mock import AsyncMock, MagicMock
from app.services.atm_service import ATMService
from app.controllers.atm_controller import ATMController
from app.schemas.atm import CashOperationRequest
from app.models import ATM, Card, Account, Transaction
from app.exceptions import ValidationError, NotFoundError
from datetime import datetime, timezone

@pytest.mark.asyncio
async def test_atm_service_withdraw_insufficient_atm_balance():
    """Test withdrawing when the ATM doesn't have enough cash."""
    mock_session = AsyncMock()
    service = ATMService(mock_session)
    
    # Mock _get_atm_and_card
    service._get_atm_and_card = AsyncMock(return_value=(
        ATM(id=1, cash_balance=Decimal('50.00'), status="ACTIVE"),
        Card(id=1, account_id=1, status="ACTIVE"),
        Account(id=1, balance=Decimal('1000.00'))
    ))
    
    with pytest.raises(ValidationError, match="ATM has insufficient cash"):
        await service.withdraw_cash(atm_id=1, card_id=1, amount=Decimal('100.00'))

@pytest.mark.asyncio
async def test_atm_service_withdraw_insufficient_account_balance():
    """Test withdrawing when the user's account doesn't have enough cash."""
    mock_session = AsyncMock()
    service = ATMService(mock_session)
    
    service._get_atm_and_card = AsyncMock(return_value=(
        ATM(id=1, cash_balance=Decimal('500.00'), status="ACTIVE"),
        Card(id=1, account_id=1, status="ACTIVE"),
        Account(id=1, balance=Decimal('50.00'))
    ))
    
    with pytest.raises(ValidationError, match="Insufficient account balance"):
        await service.withdraw_cash(atm_id=1, card_id=1, amount=Decimal('100.00'))

@pytest.mark.asyncio
async def test_atm_service_withdraw_success():
    """Test successful withdrawal."""
    mock_session = AsyncMock()
    mock_session.add = MagicMock()
    service = ATMService(mock_session)
    
    mock_atm = ATM(id=1, cash_balance=Decimal('500.00'), status="ACTIVE")
    mock_account = Account(id=1, balance=Decimal('500.00'))
    
    service._get_atm_and_card = AsyncMock(return_value=(
        mock_atm,
        Card(id=1, account_id=1, status="ACTIVE"),
        mock_account
    ))
    
    service.tx_repo = MagicMock()
    service.tx_repo.create = AsyncMock(return_value=Transaction(id=1, amount=Decimal('100.00')))
    
    tx = await service.withdraw_cash(atm_id=1, card_id=1, amount=Decimal('100.00'))
    
    assert mock_atm.cash_balance == Decimal('400.00')
    assert mock_account.balance == Decimal('400.00')
    assert tx.id == 1

@pytest.mark.asyncio
async def test_atm_controller_withdraw():
    """Test the controller layer for withdrawal."""
    mock_session = AsyncMock()
    controller = ATMController(session=mock_session)
    
    controller.service = MagicMock()
    mock_tx = Transaction(
        id=1, 
        amount=Decimal('100.00'), 
        transaction_type="WITHDRAWAL",
        status="COMPLETED",
        timestamp=datetime.now(timezone.utc)
    )
    controller.service.withdraw_cash = AsyncMock(return_value=mock_tx)
    
    # Injected from dependencies
    mock_atm = ATM(id=1)
    mock_card = Card(id=1)
    
    request = CashOperationRequest(amount=Decimal('100.00'))
    response = await controller.withdraw(mock_atm, mock_card, request)
    
    assert response.amount == Decimal('100.00')
