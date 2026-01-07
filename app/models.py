"""
Pydantic models for the Banking System API.
"""

from decimal import Decimal
from typing import Optional
from datetime import datetime

from pydantic import BaseModel, EmailStr, Field


class AccountBase(BaseModel):
    """Base model with common account fields."""
    name: str = Field(..., min_length=1, max_length=100)
    email: EmailStr
    balance: Decimal = Field(..., ge=0)
    phone_number: Optional[str] = Field(None, max_length=20)
    account_type: Optional[str] = Field(None, max_length=50)


class AccountCreate(AccountBase):
    """Model for creating a new account."""
    pass


class AccountUpdate(AccountBase):
    """Model for full update (PUT) - all base fields required."""
    pass


class AccountPatch(BaseModel):
    """Model for partial updates (PATCH) - all fields optional."""
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    email: Optional[EmailStr] = None
    balance: Optional[Decimal] = Field(None, ge=0)
    phone_number: Optional[str] = Field(None, max_length=20)
    account_type: Optional[str] = Field(None, max_length=50)


class Account(AccountBase):
    """Model for account responses (includes ID and timestamps)."""
    id: int
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True
