"""Banking System — Database Seeder."""

import asyncio
import sys
import os

# Add the backend directory to sys.path so we can import 'app' module
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from decimal import Decimal

from app.database import engine, async_session_maker, Base
from app.models import User, Employee, Customer, Account
from app.utils.security import hash_secret
from app.config.settings import get_settings

async def init_db():
    """Create all tables in the database."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    print("Database tables created successfully.")

async def seed_data(session: AsyncSession):
    """Seed the initial database state."""
    
    settings = get_settings()
    
    # 1. Seed Employee
    print("Seeding Employee...")
    result = await session.execute(select(User).filter(User.email == settings.employee_email))
    admin_user = result.scalars().first()
    
    if not admin_user:
        admin_user = User(
            email=settings.employee_email,
            password_hash=hash_secret(settings.employee_password),
            role="EMPLOYEE"
        )
        session.add(admin_user)
        await session.commit()
        await session.refresh(admin_user)
        
        employee_profile = Employee(
            user_id=admin_user.id,
            full_name="System Administrator",
            department="IT / Management"
        )
        session.add(employee_profile)
        await session.commit()
        print(f"Employee seeded: {settings.employee_email} / ***")
    else:
        print("Employee already exists.")

    # 2. Seed Central Bank Customer & MASTER_VAULT
    print("Seeding Central Bank Customer and MASTER_VAULT...")
    
    result = await session.execute(select(User).filter(User.email == "central@bank.local"))
    central_user = result.scalars().first()
    
    if not central_user:
        central_user = User(
            email="central@bank.local",
            password_hash=hash_secret("central123"),
            role="CUSTOMER"
        )
        session.add(central_user)
        await session.commit()
        await session.refresh(central_user)
        
        central_profile = Customer(
            user_id=central_user.id,
            full_name="Bank Central Entity",
            kyc_status="VERIFIED"
        )
        session.add(central_profile)
        await session.commit()
        await session.refresh(central_profile)
        
        master_vault = Account(
            customer_id=central_profile.id,
            account_number="MASTER_VAULT",
            balance=Decimal('10000000.00'),
            account_type="VAULT"
        )
        session.add(master_vault)
        await session.commit()
        print("Bank Central Entity and MASTER_VAULT account seeded with $10,000,000.00.")
    else:
        print("Central Bank Customer already exists.")

async def main():
    print("Starting database seeding process...")
    await init_db()
    
    async with async_session_maker() as session:
        await seed_data(session)
        
    print("Seeding completed.")

if __name__ == "__main__":
    asyncio.run(main())
