"""
Property-based tests for the Pydantic Account models (task 3.2).

No database required - these test pure data validation.
Run with: pytest tests/test_models.py -v
"""
from decimal import Decimal

import pytest
from hypothesis import given, strategies as st
from pydantic import ValidationError

from app.models import AccountCreate

names = st.text(min_size=1, max_size=100).filter(lambda s: "\x00" not in s)
balances = st.decimals(
    min_value=Decimal("0"),
    max_value=Decimal("999999999999.99"),
    places=2,
    allow_nan=False,
    allow_infinity=False,
)


def optional_text(max_size):
    return st.none() | st.text(max_size=max_size).filter(lambda s: "\x00" not in s)


# --- Property 1: Account Model Validation ---
# Any data that satisfies the field constraints builds a valid account, and
# the resulting model's fields match what was supplied.

@given(
    name=names,
    email=st.emails(),
    balance=balances,
    phone_number=optional_text(20),
    account_type=optional_text(50),
)
def test_valid_data_builds_account(name, email, balance, phone_number, account_type):
    account = AccountCreate(
        name=name,
        email=email,
        balance=balance,
        phone_number=phone_number,
        account_type=account_type,
    )
    assert account.name == name
    assert account.balance == balance
    assert account.phone_number == phone_number
    assert account.account_type == account_type


@given(balance=st.decimals(max_value=Decimal("-0.01"), allow_nan=False, allow_infinity=False))
def test_negative_balance_is_rejected(balance):
    with pytest.raises(ValidationError):
        AccountCreate(name="Test User", email="test@example.com", balance=balance)


def test_missing_required_fields_are_rejected():
    with pytest.raises(ValidationError):
        AccountCreate(email="test@example.com", balance=Decimal("10.00"))
    with pytest.raises(ValidationError):
        AccountCreate(name="Test User", balance=Decimal("10.00"))
    with pytest.raises(ValidationError):
        AccountCreate(name="Test User", email="test@example.com")


# --- Property 2: Email Format Validation ---
# Well-formed emails are accepted; strings that aren't valid emails are rejected.

@given(email=st.emails())
def test_valid_email_is_accepted(email):
    account = AccountCreate(name="Test User", email=email, balance=Decimal("100.00"))
    assert "@" in account.email


@given(
    email=st.text(min_size=1, max_size=30).filter(
        lambda s: "@" not in s and "\x00" not in s
    )
)
def test_email_without_at_sign_is_rejected(email):
    with pytest.raises(ValidationError):
        AccountCreate(name="Test User", email=email, balance=Decimal("100.00"))
