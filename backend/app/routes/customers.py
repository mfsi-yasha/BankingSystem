"""Banking System — Customer Routes."""

from typing import List
from fastapi import APIRouter, Depends, Query
from app.schemas.accounts import AccountResponse, TransactionResponse, TransferRequest
from app.controllers.customer_controller import CustomerController
from app.dependencies import RequireRole
from app.models import User

router = APIRouter(prefix="/customers", tags=["Customer Operations"])

# Apply RBAC strictly for all routes in this router
customer_role_checker = RequireRole(["CUSTOMER"])

@router.get("/accounts", response_model=List[AccountResponse], summary="View Account Details")
async def get_accounts(
    controller: CustomerController = Depends(),
    current_user: User = Depends(customer_role_checker)
):
    """
    Retrieve all accounts linked to the authenticated customer.
    Requires an active CUSTOMER session.
    """
    return await controller.view_accounts(current_user.id)

@router.post("/accounts/{account_id}/transfer", response_model=TransactionResponse, summary="Transfer Money")
async def transfer_money(
    account_id: int,
    request: TransferRequest,
    controller: CustomerController = Depends(),
    current_user: User = Depends(customer_role_checker)
):
    """
    Execute an atomic transfer from the specified account to another account number.
    Requires an active CUSTOMER session.
    """
    return await controller.perform_transfer(current_user.id, account_id, request)

@router.get("/accounts/{account_id}/transactions", response_model=List[TransactionResponse], summary="View Transaction History")
async def get_transactions(
    account_id: int,
    skip: int = Query(0, ge=0, description="Pagination skip offset"),
    limit: int = Query(10, ge=1, le=100, description="Pagination limit"),
    controller: CustomerController = Depends(),
    current_user: User = Depends(customer_role_checker)
):
    """
    Retrieve transaction history for a given account with pagination.
    Requires an active CUSTOMER session.
    """
    return await controller.view_transactions(current_user.id, account_id, skip, limit)
