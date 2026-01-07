"""
Database layer for the Banking System.

Provides CRUD operations for account management.
"""

from typing import Optional
from contextlib import contextmanager

import psycopg2
from psycopg2.extras import RealDictCursor

from app.config import DATABASE_CONFIG
from app.models import Account, AccountCreate, AccountUpdate, AccountPatch


def get_connection():
    """Create a new database connection."""
    return psycopg2.connect(
        host=DATABASE_CONFIG["host"],
        port=DATABASE_CONFIG["port"],
        database=DATABASE_CONFIG["database"],
        user=DATABASE_CONFIG["user"],
        password=DATABASE_CONFIG["password"],
    )


def get_all_accounts() -> list[Account]:
    """Retrieve all accounts from the database."""
    with get_connection() as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute("""
                SELECT id, name, email, balance, phone_number, account_type, 
                       created_at, updated_at
                FROM accounts
                ORDER BY id
            """)
            rows = cur.fetchall()
            return [Account(**row) for row in rows]


def get_account_by_id(account_id: int) -> Optional[Account]:
    """Retrieve a single account by its ID."""
    with get_connection() as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute("""
                SELECT id, name, email, balance, phone_number, account_type,
                       created_at, updated_at
                FROM accounts
                WHERE id = %s
            """, (account_id,))
            row = cur.fetchone()
            return Account(**row) if row else None


def create_account(data: AccountCreate) -> Account:
    """Create a new account in the database."""
    with get_connection() as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute("""
                INSERT INTO accounts (name, email, balance, phone_number, account_type)
                VALUES (%s, %s, %s, %s, %s)
                RETURNING id, name, email, balance, phone_number, account_type,
                          created_at, updated_at
            """, (
                data.name,
                data.email,
                data.balance,
                data.phone_number,
                data.account_type,
            ))
            conn.commit()
            row = cur.fetchone()
            return Account(**row)


def update_account(account_id: int, data: AccountUpdate) -> Optional[Account]:
    """Full update of an existing account (PUT). Returns None if not found."""
    with get_connection() as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute("SELECT id FROM accounts WHERE id = %s", (account_id,))
            if cur.fetchone() is None:
                return None
            
            cur.execute("""
                UPDATE accounts
                SET name = %s, email = %s, balance = %s, phone_number = %s, account_type = %s,
                    updated_at = CURRENT_TIMESTAMP
                WHERE id = %s
                RETURNING id, name, email, balance, phone_number, account_type,
                          created_at, updated_at
            """, (
                data.name,
                data.email,
                data.balance,
                data.phone_number,
                data.account_type,
                account_id,
            ))
            conn.commit()
            row = cur.fetchone()
            return Account(**row) if row else None


def patch_account(account_id: int, data: AccountPatch) -> Optional[Account]:
    """Partial update of an existing account (PATCH). Returns None if not found."""
    update_data = data.model_dump(exclude_unset=True)
    
    if not update_data:
        return get_account_by_id(account_id)
    
    update_fields = [f"{field} = %s" for field in update_data.keys()]
    update_fields.append("updated_at = CURRENT_TIMESTAMP")
    values = list(update_data.values()) + [account_id]
    
    with get_connection() as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute("SELECT id FROM accounts WHERE id = %s", (account_id,))
            if cur.fetchone() is None:
                return None
            
            cur.execute(f"""
                UPDATE accounts
                SET {', '.join(update_fields)}
                WHERE id = %s
                RETURNING id, name, email, balance, phone_number, account_type,
                          created_at, updated_at
            """, values)
            conn.commit()
            row = cur.fetchone()
            return Account(**row) if row else None


def delete_account(account_id: int) -> bool:
    """Delete an account. Returns True if deleted, False if not found."""
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM accounts WHERE id = %s RETURNING id", (account_id,))
            conn.commit()
            return cur.fetchone() is not None


def clear_all_accounts():
    """Clear all accounts from the database (for teardown)."""
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM accounts")
            conn.commit()
