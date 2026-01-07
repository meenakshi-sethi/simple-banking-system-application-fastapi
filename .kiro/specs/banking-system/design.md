# Design Document: Banking System

## Overview

The Banking System is a full-stack application designed for teaching REST API concepts, CRUD operations, and database interactions. It consists of three main components:

1. **PostgreSQL Database** - Containerized data storage for account information
2. **FastAPI Backend** - REST API with Pydantic models for type-safe data handling
3. **Jinja2 Web UI** - Server-side rendered HTML templates for user interaction

The architecture follows a simple three-tier pattern optimized for learning and demonstration purposes.

## Architecture

```mermaid
graph TB
    subgraph "Client Layer"
        UI[Web Browser]
    end
    
    subgraph "Application Layer"
        FastAPI[FastAPI Server]
        Templates[Jinja2 Templates]
        Models[Pydantic Models]
    end
    
    subgraph "Data Layer"
        DB[(PostgreSQL Container)]
    end
    
    UI -->|HTTP Requests| FastAPI
    FastAPI -->|Renders| Templates
    FastAPI -->|Validates| Models
    FastAPI -->|SQL Queries| DB
    Templates -->|HTML Response| UI
```

### Request Flow

```mermaid
sequenceDiagram
    participant Browser
    participant FastAPI
    participant Pydantic
    participant Database
    
    Browser->>FastAPI: HTTP Request (e.g., POST /accounts)
    FastAPI->>Pydantic: Validate Request Body
    alt Validation Fails
        Pydantic-->>FastAPI: ValidationError
        FastAPI-->>Browser: 422 Unprocessable Entity
    else Validation Passes
        Pydantic-->>FastAPI: Validated Model
        FastAPI->>Database: Execute SQL Query
        Database-->>FastAPI: Query Result
        FastAPI-->>Browser: JSON Response / HTML Page
    end
```

## Components and Interfaces

### 1. Database Component

**Location:** `data/`

| File | Purpose |
|------|---------|
| `ddl.sql` | Table creation scripts |
| `dml.sql` | Sample data insertion |

**Table Schema:**
```sql
CREATE TABLE accounts (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(255) NOT NULL UNIQUE,
    balance DECIMAL(15, 2) NOT NULL DEFAULT 0.00,
    phone_number VARCHAR(20),
    account_type VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### 2. API Component

**Location:** `app/`

| Module | Purpose |
|--------|---------|
| `main.py` | FastAPI application entry point, route definitions |
| `models.py` | Pydantic models for request/response validation |
| `database.py` | Database connection and query functions |
| `config.py` | Configuration settings (DB connection, etc.) |

**REST API Endpoints** (`/api/v1/`):

| Method | Endpoint | Description | Request Body | Response | Status Codes |
|--------|----------|-------------|--------------|----------|--------------|
| GET | `/api/v1/accounts` | List all accounts | - | `List[Account]` | 200 |
| GET | `/api/v1/accounts/{id}` | Get account by ID | - | `Account` | 200, 404 |
| POST | `/api/v1/accounts` | Create new account | `AccountCreate` | `Account` | 201, 422 |
| PUT | `/api/v1/accounts/{id}` | Full update | `AccountUpdate` | `Account` | 200, 404, 422 |
| PATCH | `/api/v1/accounts/{id}` | Partial update | `AccountPatch` | `Account` | 200, 404, 422 |
| DELETE | `/api/v1/accounts/{id}` | Delete account | - | - | 204, 404 |
| DELETE | `/api/v1/admin/teardown` | Clear all data | - | - | 204 |

**RESTful Design Principles:**
- Resources identified by nouns (`/accounts`, not `/getAccounts`)
- HTTP methods indicate actions (GET=read, POST=create, PUT=replace, PATCH=partial update, DELETE=remove)
- Proper status codes (201 Created, 204 No Content, 404 Not Found, 422 Validation Error)
- API versioning via URL prefix (`/api/v1/`)
- Stateless - no server-side session state

**UI Routes** (HTML pages that consume the API):

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Home page with account list |
| GET | `/ui/accounts/new` | New account form |
| GET | `/ui/accounts/{id}/edit` | Edit account form |

### 3. UI Component

**Location:** `app/templates/`

| Template | Purpose |
|----------|---------|
| `base.html` | Base layout with common styles |
| `index.html` | Account list view |
| `form.html` | Create/Edit account form |

The UI uses simple HTML with minimal CSS for styling. No JavaScript frameworks - just basic form submissions and page reloads for simplicity.

### 4. Infrastructure Component

**Location:** Project root

| File | Purpose |
|------|---------|
| `docker-compose.yml` | PostgreSQL container definition |
| `setup.sh` | Environment setup script |
| `teardown.sh` | Cleanup script |
| `requirements.txt` | Python dependencies |

## Data Models

### Pydantic Models

```python
from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from decimal import Decimal

class AccountBase(BaseModel):
    """Base model with common fields"""
    name: str = Field(..., min_length=1, max_length=100)
    email: EmailStr
    balance: Decimal = Field(..., ge=0, decimal_places=2)
    phone_number: Optional[str] = Field(None, max_length=20)
    account_type: Optional[str] = Field(None, max_length=50)

class AccountCreate(AccountBase):
    """Model for creating a new account"""
    pass

class AccountPatch(BaseModel):
    """Model for partial updates (PATCH) - all fields optional"""
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    email: Optional[EmailStr] = None
    balance: Optional[Decimal] = Field(None, ge=0)
    phone_number: Optional[str] = Field(None, max_length=20)
    account_type: Optional[str] = Field(None, max_length=50)

class Account(AccountBase):
    """Model for account responses (includes ID)"""
    id: int
    
    class Config:
        from_attributes = True
```

### Database Entity Relationship

```mermaid
erDiagram
    ACCOUNTS {
        int id PK
        varchar name
        varchar email UK
        decimal balance
        varchar phone_number
        varchar account_type
        timestamp created_at
        timestamp updated_at
    }
```

## Error Handling

### HTTP Error Responses

| Status Code | Scenario | Response Body |
|-------------|----------|---------------|
| 400 | Invalid request data | `{"detail": "Validation error message"}` |
| 404 | Account not found | `{"detail": "Account with id {id} not found"}` |
| 422 | Pydantic validation failure | `{"detail": [{"loc": [...], "msg": "...", "type": "..."}]}` |
| 500 | Database/server error | `{"detail": "Internal server error"}` |

### Error Handling Strategy

1. **Validation Errors**: Pydantic automatically returns 422 with detailed error messages
2. **Not Found Errors**: Explicit checks before database operations, raise HTTPException(404)
3. **Database Errors**: Try-catch blocks with logging, return generic 500 to client
4. **UI Errors**: Flash messages displayed on page reload



## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system—essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Property 1: Account Model Validation

*For any* dictionary of account data, the Pydantic AccountCreate model should accept it if and only if it contains valid values for all required fields (name, email, balance), regardless of whether optional fields (phone_number, account_type) are present.

**Validates: Requirements 2.1, 2.2**

### Property 2: Email Format Validation

*For any* string provided as an email field, the Account model should accept it if and only if it matches a valid email format (contains @ symbol, valid domain structure).

**Validates: Requirements 2.3**

### Property 3: Create-Read Round Trip

*For any* valid account data, creating an account via POST `/accounts` and then retrieving it via GET `/accounts/{id}` should return account data equivalent to the original input (with the addition of the generated ID).

**Validates: Requirements 3.1, 3.3**

### Property 4: Update Round Trip

*For any* existing account and any valid update data, updating via PUT `/accounts/{id}` and then retrieving via GET `/accounts/{id}` should return account data reflecting all the updates.

**Validates: Requirements 3.5**

### Property 5: Delete Removes Account

*For any* existing account, after deleting it via DELETE `/accounts/{id}`, a subsequent GET `/accounts/{id}` should return a 404 error.

**Validates: Requirements 3.7**

### Property 6: Non-Existent ID Returns 404

*For any* ID that does not exist in the database, GET `/accounts/{id}`, PUT `/accounts/{id}`, and DELETE `/accounts/{id}` should all return a 404 status code.

**Validates: Requirements 3.4, 3.6, 3.8**

### Property 7: List Returns All Accounts

*For any* set of N accounts created in the database, GET `/accounts` should return a list containing exactly N accounts, and each created account should be present in the list.

**Validates: Requirements 3.2**

### Property 8: Teardown Clears All Data

*For any* state of the database with N accounts (where N > 0), after calling DELETE `/admin/teardown`, GET `/accounts` should return an empty list.

**Validates: Requirements 7.1**

## Testing Strategy

### Testing Framework (Simplified for Learning)

- **Basic Tests**: pytest with FastAPI TestClient
- **Test Database**: SQLite in-memory database for fast, isolated tests

The testing setup is intentionally minimal to serve as a starting point. Students can extend it as a learning exercise.

### Test Structure

```
tests/
├── conftest.py           # Shared fixtures (test client, test DB)
└── test_api.py           # Basic API endpoint test example
```

### Example Test

A simple example test is provided to demonstrate the pattern:

```python
from fastapi.testclient import TestClient

def test_create_account(client):
    """Example test - students can add more tests as an exercise"""
    response = client.post("/accounts", json={
        "name": "Test User",
        "email": "test@example.com",
        "balance": 100.00
    })
    assert response.status_code == 200
    assert response.json()["name"] == "Test User"
```

### Student Exercises

Students can extend the project by:
1. Adding validation for balance (non-negative)
2. Adding validation for phone number format
3. Writing more comprehensive tests
4. Adding property-based tests with Hypothesis
