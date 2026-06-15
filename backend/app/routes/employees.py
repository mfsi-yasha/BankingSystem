"""Banking System — Employee Routes."""

from typing import List
from fastapi import APIRouter, Depends, Body, Query
from app.schemas.users import UserCreate, CustomerProfileCreate, CustomerProfileResponse
from app.schemas.atm import ATMCreate, ATMResponse, ATMLoadRequest, ATMUpdate
from app.controllers.employee_controller import EmployeeController
from app.dependencies import RequireRole
from app.models import User

router = APIRouter(prefix="/employees", tags=["Employee Operations"])

# Apply RBAC strictly for all routes in this router
employee_role_checker = RequireRole(["EMPLOYEE"])

@router.post("/customers", response_model=CustomerProfileResponse, summary="Create a new Customer")
async def create_customer(
    user_in: UserCreate = Body(...),
    profile_in: CustomerProfileCreate = Body(...),
    controller: EmployeeController = Depends(),
    current_user: User = Depends(employee_role_checker)
):
    """
    Register a new customer. Requires an active EMPLOYEE session.
    """
    return await controller.create_new_customer(user_in, profile_in)

@router.post("/atms", response_model=ATMResponse, summary="Register a new ATM")
async def create_atm(
    request: ATMCreate,
    controller: EmployeeController = Depends(),
    current_user: User = Depends(employee_role_checker)
):
    """
    Register a new physical ATM machine. Requires an active EMPLOYEE session.
    """
    return await controller.register_atm(request)

@router.post("/atms/{atm_id}/load", response_model=ATMResponse, summary="Load cash into ATM")
async def load_atm_cash(
    atm_id: int,
    request: ATMLoadRequest,
    controller: EmployeeController = Depends(),
    current_user: User = Depends(employee_role_checker)
):
    """
    Load physical cash into an ATM. Deducts from MASTER_VAULT.
    Requires an active EMPLOYEE session.
    """
    return await controller.load_atm(atm_id, request)

@router.get("/atms", response_model=List[ATMResponse], summary="List all ATMs")
async def list_atms(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    controller: EmployeeController = Depends(),
    current_user: User = Depends(employee_role_checker)
):
    """
    List all ATMs in the system.
    Requires an active EMPLOYEE session.
    """
    return await controller.get_all_atms(skip, limit)

@router.put("/atms/{atm_id}", response_model=ATMResponse, summary="Update ATM details")
async def update_atm(
    atm_id: int,
    request: ATMUpdate,
    controller: EmployeeController = Depends(),
    current_user: User = Depends(employee_role_checker)
):
    """
    Update ATM details, such as location, status, or manually adjusting cash_balance.
    Requires an active EMPLOYEE session.
    """
    return await controller.update_atm(atm_id, request)
