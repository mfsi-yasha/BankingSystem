"""Banking System — ATM Routes."""

from typing import List
from fastapi import APIRouter, Depends
from app.schemas.accounts import TransactionResponse
from app.schemas.atm import CashOperationRequest, ChangePINRequest
from app.controllers.atm_controller import ATMController
from app.dependencies import get_current_card
from app.models import Card

router = APIRouter(prefix="/atm", tags=["ATM Operations"])

@router.post("/{atm_id}/withdraw", response_model=TransactionResponse, summary="ATM Cash Withdrawal")
async def withdraw_cash(
    atm_id: int,
    request: CashOperationRequest,
    controller: ATMController = Depends(),
    current_card: Card = Depends(get_current_card)
):
    """
    Withdraw cash from an ATM machine.
    Requires a valid ATM card session token (Bearer token).
    """
    return await controller.withdraw(atm_id, current_card.id, request)

@router.post("/{atm_id}/deposit", response_model=TransactionResponse, summary="ATM Cash Deposit")
async def deposit_cash(
    atm_id: int,
    request: CashOperationRequest,
    controller: ATMController = Depends(),
    current_card: Card = Depends(get_current_card)
):
    """
    Deposit physical cash into an ATM machine.
    Requires a valid ATM card session token (Bearer token).
    """
    return await controller.deposit(atm_id, current_card.id, request)

@router.get("/statement", response_model=List[TransactionResponse], summary="ATM Mini Statement")
async def get_mini_statement(
    controller: ATMController = Depends(),
    current_card: Card = Depends(get_current_card)
):
    """
    Fetch the last 10 transactions for the account linked to the card.
    Requires a valid ATM card session token (Bearer token).
    """
    return await controller.get_statement(current_card.id)

@router.put("/pin", summary="Change ATM Card PIN")
async def change_atm_pin(
    request: ChangePINRequest,
    controller: ATMController = Depends(),
    current_card: Card = Depends(get_current_card)
):
    """
    Change the ATM card PIN.
    Requires a valid ATM card session token (Bearer token).
    """
    return await controller.change_pin(current_card.id, request)
