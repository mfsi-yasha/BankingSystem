"""Banking System — ORM Models."""

from datetime import datetime
from typing import Optional

from sqlalchemy import (
    Column,
    DateTime,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
)
from sqlalchemy.orm import relationship

from app.database import Base


class User(Base):
    """Represents an authenticated user of the banking system."""
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    password_hash = Column(String, nullable=False)
    role = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    customer = relationship("Customer", back_populates="user", uselist=False, cascade="all, delete-orphan")
    employee = relationship("Employee", back_populates="user", uselist=False, cascade="all, delete-orphan")
    login_sessions = relationship("LoginSession", back_populates="user", cascade="all, delete-orphan")


class Customer(Base):
    """Represents a bank customer, linked to a User account."""
    __tablename__ = "customers"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True, nullable=False)
    full_name = Column(String, nullable=False)
    phone = Column(String, nullable=True)
    address = Column(Text, nullable=True)
    kyc_status = Column(String, nullable=False)

    user = relationship("User", back_populates="customer")
    accounts = relationship("Account", back_populates="customer", cascade="all, delete-orphan")


class Employee(Base):
    """Represents a bank employee (e.g., teller, manager), linked to a User account."""
    __tablename__ = "employees"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True, nullable=False)
    full_name = Column(String, nullable=False)
    phone = Column(String, nullable=True)
    department = Column(String, nullable=False)

    user = relationship("User", back_populates="employee")


class Account(Base):
    """Represents a financial account (e.g., checking, savings) owned by a Customer."""
    __tablename__ = "accounts"

    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, ForeignKey("customers.id"), index=True, nullable=False)
    account_number = Column(String, unique=True, index=True, nullable=False)
    balance = Column(Numeric(12, 2), nullable=False, default=0.0)
    account_type = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    customer = relationship("Customer", back_populates="accounts")
    cards = relationship("Card", back_populates="account", cascade="all, delete-orphan")
    transactions_sent = relationship("Transaction", foreign_keys="[Transaction.from_account_id]", back_populates="from_account")
    transactions_received = relationship("Transaction", foreign_keys="[Transaction.to_account_id]", back_populates="to_account")


class ATM(Base):
    """Represents a physical ATM machine where transactions can occur."""
    __tablename__ = "atms"

    id = Column(Integer, primary_key=True, index=True)
    machine_id = Column(String, unique=True, index=True, nullable=False)
    location = Column(Text, nullable=False)
    cash_balance = Column(Numeric(12, 2), nullable=False, default=0.0)
    status = Column(String, nullable=False)
    last_serviced = Column(DateTime, nullable=True)

    transactions = relationship("Transaction", back_populates="atm")


class Card(Base):
    """Represents a debit or credit card linked to a specific Account."""
    __tablename__ = "cards"

    id = Column(Integer, primary_key=True, index=True)
    account_id = Column(Integer, ForeignKey("accounts.id"), index=True, nullable=False)
    card_number = Column(String, unique=True, index=True, nullable=False)
    pin_hash = Column(String, nullable=False)
    cvv_hash = Column(String, nullable=False)
    expiration_date = Column(DateTime, nullable=False)
    status = Column(String, nullable=False)
    issued_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    account = relationship("Account", back_populates="cards")


class Transaction(Base):
    """Represents a financial movement of funds between accounts or an ATM."""
    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True, index=True)
    from_account_id = Column(Integer, ForeignKey("accounts.id"), index=True, nullable=True)
    to_account_id = Column(Integer, ForeignKey("accounts.id"), index=True, nullable=True)
    atm_id = Column(Integer, ForeignKey("atms.id"), index=True, nullable=True)
    amount = Column(Numeric(12, 2), nullable=False)
    transaction_type = Column(String, nullable=False)
    status = Column(String, nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow, nullable=False)

    from_account = relationship("Account", foreign_keys=[from_account_id], back_populates="transactions_sent")
    to_account = relationship("Account", foreign_keys=[to_account_id], back_populates="transactions_received")
    atm = relationship("ATM", back_populates="transactions")


class LoginSession(Base):
    """Tracks user login sessions for security and auditing."""
    __tablename__ = "login_sessions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True, nullable=False)
    ip_address = Column(String, nullable=True)
    device_info = Column(String, nullable=True)
    login_time = Column(DateTime, default=datetime.utcnow, nullable=False)
    logout_time = Column(DateTime, nullable=True)

    user = relationship("User", back_populates="login_sessions")
