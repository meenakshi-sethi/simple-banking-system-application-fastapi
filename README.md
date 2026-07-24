# Banking System

A simple Banking System application for teaching REST API concepts, CRUD operations, and database interactions.

## Tech Stack

- **FastAPI** - Modern Python web framework
- **PostgreSQL** - Database (containerized with Docker)
- **Pydantic** - Data validation
- **Jinja2** - HTML templates (coming soon)

## Quick Start

### Prerequisites

- Python 3.10+
- Docker (for PostgreSQL)
- uv (Python package manager)

### Installation

```bash
# Install dependencies
uv sync

# Or with pip
pip install -r requirements.txt
```

### Running the Server

```bash
# With uv
uv run uvicorn app.main:app --reload

# Or with activated venv
source .venv/bin/activate
uvicorn app.main:app --reload
```

### Test the Server

```bash
# Health check (no database required)
curl http://localhost:8000/health
```

## Running Tests

```bash
# Install test dependencies (adds pytest, hypothesis, httpx on top of requirements.txt)
pip install -r requirements-dev.txt

# Model validation tests (no database required)
pytest tests/test_models.py -v

# Full suite, including API property tests (requires the database - run ./setup.sh first)
pytest tests/ -v
```

The API tests (`tests/test_api.py`) clear the accounts table before and after each test, and are skipped automatically if PostgreSQL isn't reachable.

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/health` | Health check |
| GET | `/accounts` | List all accounts |
| GET | `/accounts/{id}` | Get account by ID |
| POST | `/accounts` | Create new account |
| PUT | `/accounts/{id}` | Update account |
| DELETE | `/accounts/{id}` | Delete account |
| DELETE | `/admin/teardown` | Clear all data |

## API Documentation

Once the server is running:

- **Swagger UI**: http://localhost:8000/docs
- **OpenAPI JSON**: http://localhost:8000/openapi.json
- **ReDoc**: http://localhost:8000/redoc

## Project Structure

```
banking-system/
├── app/
│   ├── __init__.py
│   ├── config.py      # Database configuration
│   ├── database.py    # CRUD operations
│   ├── main.py        # FastAPI application
│   ├── models.py      # Pydantic models
│   └── templates/     # Jinja2 templates (coming soon)
├── data/
│   ├── ddl.sql        # Database schema
│   └── dml.sql        # Sample data
├── tests/             # Test files
├── .gitignore
├── README.md
└── requirements.txt
```

## License

For educational purposes.
