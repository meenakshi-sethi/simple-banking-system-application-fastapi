"""
FastAPI application for the Banking System.

Provides REST API endpoints for account management and a web UI.
"""

from fastapi import FastAPI, HTTPException, Request, APIRouter, Response, status
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates

from app.models import Account, AccountCreate, AccountUpdate, AccountPatch
from app.database import (
    get_all_accounts,
    get_account_by_id,
    create_account,
    update_account,
    patch_account,
    delete_account,
    clear_all_accounts,
)

app = FastAPI(
    title="Banking System API",
    description="A simple Banking System for teaching REST API concepts",
    version="1.0.0",
)

# Set up Jinja2 templates
templates = Jinja2Templates(directory="app/templates")

# Create API router with /api/v1 prefix
api_router = APIRouter(prefix="/api/v1")

# Create UI router with /ui prefix
ui_router = APIRouter(prefix="/ui")


# --- Helper for flash messages ---
# Simple in-memory flash message storage (for learning purposes)
flash_messages: list[dict] = []


def add_flash(message: str, msg_type: str = "success"):
    """Add a flash message to be displayed on the next page."""
    flash_messages.append({"text": message, "type": msg_type})


def get_and_clear_flash():
    """Get all flash messages and clear them."""
    global flash_messages
    messages = flash_messages.copy()
    flash_messages = []
    return messages


# --- Health Check / Test Endpoint ---

@app.get("/health")
def health_check():
    """Simple health check endpoint - no database required."""
    return {"status": "ok", "message": "The answer to the universe is 14"}


# --- RESTful API Endpoints (under /api/v1/) ---

@api_router.get("/accounts", response_model=list[Account])
def list_accounts():
    """List all accounts."""
    return get_all_accounts()


@api_router.get("/accounts/{account_id}", response_model=Account)
def get_account(account_id: int):
    """Get account by ID. Returns 404 if not found."""
    account = get_account_by_id(account_id)
    if account is None:
        raise HTTPException(status_code=404, detail=f"Account with id {account_id} not found")
    return account


@api_router.post("/accounts", response_model=Account, status_code=status.HTTP_201_CREATED)
def create_new_account(data: AccountCreate):
    """Create a new account. Returns 201 Created."""
    return create_account(data)


@api_router.put("/accounts/{account_id}", response_model=Account)
def update_existing_account(account_id: int, data: AccountUpdate):
    """Full update of an existing account. Returns 404 if not found."""
    account = update_account(account_id, data)
    if account is None:
        raise HTTPException(status_code=404, detail=f"Account with id {account_id} not found")
    return account


@api_router.patch("/accounts/{account_id}", response_model=Account)
def patch_existing_account(account_id: int, data: AccountPatch):
    """Partial update of an existing account. Returns 404 if not found."""
    account = patch_account(account_id, data)
    if account is None:
        raise HTTPException(status_code=404, detail=f"Account with id {account_id} not found")
    return account


@api_router.delete("/accounts/{account_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_existing_account(account_id: int):
    """Delete an account. Returns 204 No Content on success, 404 if not found."""
    deleted = delete_account(account_id)
    if not deleted:
        raise HTTPException(status_code=404, detail=f"Account with id {account_id} not found")
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@api_router.delete("/admin/teardown", status_code=status.HTTP_204_NO_CONTENT)
def teardown():
    """Clear all data from the database. Returns 204 No Content."""
    clear_all_accounts()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# Include the API router
app.include_router(api_router)


# --- UI Routes (under /ui/) ---
# The UI uses JavaScript fetch to call the REST API endpoints for CRUD operations.
# These routes only serve HTML pages - all data operations go through /api/v1/

@ui_router.get("/accounts/new", response_class=HTMLResponse)
def new_account_form(request: Request):
    """Display form to create a new account."""
    return templates.TemplateResponse(
        "form.html",
        {"request": request, "account": None, "messages": get_and_clear_flash()}
    )


@ui_router.get("/accounts/{account_id}/edit", response_class=HTMLResponse)
def edit_account_form(request: Request, account_id: int):
    """Display form to edit an existing account."""
    account = get_account_by_id(account_id)
    if account is None:
        add_flash(f"Account with id {account_id} not found", "error")
        return RedirectResponse(url="/", status_code=303)
    return templates.TemplateResponse(
        "form.html",
        {"request": request, "account": account, "messages": get_and_clear_flash()}
    )


# Include the UI router
app.include_router(ui_router)


# --- Home Page (root route) ---

@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    """Home page - display list of all accounts."""
    try:
        accounts = get_all_accounts()
    except Exception as e:
        accounts = []
        add_flash(f"Database connection error: {str(e)}", "error")
    return templates.TemplateResponse(
        "index.html",
        {"request": request, "accounts": accounts, "messages": get_and_clear_flash()}
    )
