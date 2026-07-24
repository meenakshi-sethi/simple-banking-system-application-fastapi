# Implementation Plan: Banking System

## Overview

This implementation plan builds a simple Banking System for teaching REST API concepts. The tasks are ordered to build incrementally: database first, then models, then API, then UI, and finally infrastructure scripts.

## Tasks

- [x] 1. Set up project structure and dependencies
  - Create directory structure: `app/`, `app/templates/`, `data/`, `tests/`
  - Create `requirements.txt` with FastAPI, uvicorn, psycopg2-binary, pydantic[email], jinja2, python-multipart
  - Create `app/__init__.py` and `app/config.py` with database connection settings
  - Create `.gitignore` for Python/venv/IDE files
  - Create `README.md` with project overview and setup instructions
  - _Requirements: 2.1, 3.1_

- [x] 2. Create database schema and seed data
  - [x] 2.1 Create `data/ddl.sql` with accounts table (id, name, email, balance, phone_number, account_type, created_at, updated_at)
    - _Requirements: 1.1, 1.3, 1.4_
  - [x] 2.2 Create `data/dml.sql` with sample account data (2-3 example accounts)
    - _Requirements: 1.2_

- [x] 3. Implement Pydantic data models
  - [x] 3.1 Create `app/models.py` with AccountBase, AccountCreate, AccountUpdate, and Account models
    - Include EmailStr validation for email field
    - Define required fields (name, email, balance) and optional fields (phone_number, account_type)
    - _Requirements: 2.1, 2.2, 2.3_
  - [x]* 3.2 Write property test for Account model validation
    - **Property 1: Account Model Validation**
    - **Property 2: Email Format Validation**
    - **Validates: Requirements 2.1, 2.2, 2.3**
    - Implemented in `tests/test_models.py` using Hypothesis

- [x] 4. Implement database layer
  - [x] 4.1 Create `app/database.py` with connection pool and CRUD functions
    - `get_all_accounts()`, `get_account_by_id(id)`, `create_account(data)`, `update_account(id, data)`, `delete_account(id)`, `clear_all_accounts()`
    - _Requirements: 3.1, 3.2, 3.3, 3.5, 3.7, 7.1_

- [x] 5. Implement REST API endpoints
  - [x] 5.1 Create `app/main.py` with FastAPI app and API routes
    - GET `/accounts` - list all accounts
    - GET `/accounts/{id}` - get account by ID (404 if not found)
    - POST `/accounts` - create new account
    - PUT `/accounts/{id}` - update account (404 if not found)
    - DELETE `/accounts/{id}` - delete account (404 if not found)
    - DELETE `/admin/teardown` - clear all data
    - _Requirements: 3.1, 3.2, 3.3, 3.4, 3.5, 3.6, 3.7, 3.8, 7.1_
  - [x] 5.3 Refactor API to be RESTful with proper conventions
    - Move all API endpoints under `/api/v1/` prefix
    - Add PATCH `/api/v1/accounts/{id}` for partial updates
    - Return proper status codes: 201 Created, 204 No Content, 404 Not Found
    - Ensure DELETE returns 204 (no body) instead of JSON message
    - _Requirements: 3.1, 3.2, 3.3, 3.4, 3.5, 3.6, 3.7, 3.8, 3.9, 3.10, 7.1_
  - [x]* 5.2 Write property tests for API CRUD operations
    - **Property 3: Create-Read Round Trip**
    - **Property 4: Update Round Trip**
    - **Property 5: Delete Removes Account**
    - **Property 6: Non-Existent ID Returns 404**
    - **Property 7: List Returns All Accounts**
    - **Property 8: Teardown Clears All Data**
    - **Validates: Requirements 3.1-3.10, 7.1**
    - Implemented in `tests/test_api.py` using Hypothesis + FastAPI TestClient (requires a running database, see `./setup.sh`)

- [x] 6. Checkpoint - Verify API works
  - Ensure all API endpoints work correctly
  - Test with curl or API client
  - Ask the user if questions arise

- [x] 7. Implement web UI with Jinja2 templates
  - [x] 7.1 Create `app/templates/base.html` with basic layout and CSS
    - Simple, clean styling for learning purposes
    - _Requirements: 5.1_
  - [x] 7.2 Create `app/templates/index.html` for account list view
    - Display all accounts in a table
    - Links to edit and delete each account
    - Link to create new account
    - _Requirements: 5.1, 5.3, 5.4_
  - [x] 7.3 Create `app/templates/form.html` for create/edit account form
    - Form fields for all account attributes
    - Submit button and cancel link
    - _Requirements: 5.2, 5.3_
  - [x] 7.4 Add UI routes to `app/main.py`
    - GET `/` - home page with account list
    - GET `/ui/accounts/new` - new account form
    - GET `/ui/accounts/{id}/edit` - edit account form
    - UI forms submit to API endpoints via JavaScript fetch or form action
    - Flash messages for success/error feedback
    - _Requirements: 5.1, 5.2, 5.3, 5.4, 5.5, 5.6_
  - [x] 7.5 Update UI to use RESTful API endpoints
    - Update templates to call `/api/v1/accounts` endpoints
    - Move UI routes under `/ui/` prefix for clarity
    - Use JavaScript fetch for form submissions to REST API
    - _Requirements: 5.1, 5.2, 5.3, 5.4, 5.5, 5.6_

- [x] 8. Checkpoint - Verify UI works
  - Ensure all UI pages render correctly
  - Test create, edit, delete flows through the browser
  - Ask the user if questions arise

- [x] 9. Create Docker and infrastructure files
  - [x] 9.1 Create `docker-compose.yml` for PostgreSQL container
    - PostgreSQL 18 with environment variables for credentials
    - Volume mount for data persistence
    - Port mapping (5492)
    - _Requirements: 6.3_
  - [x] 9.2 Create `setup.sh` script
    - Check if Docker is installed and running
    - Check if PostgreSQL container exists
    - Start container with docker-compose
    - Wait for database to be ready
    - Run DDL and DML scripts
    - Start FastAPI application
    - _Requirements: 6.1, 6.2, 6.3, 6.4, 6.5, 6.6_
  - [x] 9.3 Create `teardown.sh` script
    - Stop the FastAPI application
    - Stop and remove the PostgreSQL container
    - _Requirements: 7.2, 7.3_

## Notes

- Tasks marked with `*` are optional property-based tests that can be skipped for faster MVP
- The project is designed for learning - keep code simple and well-commented
- Students can extend the project by adding more validations and tests
- Each task references specific requirements for traceability
