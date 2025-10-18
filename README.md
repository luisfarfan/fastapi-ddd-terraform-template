# Luppa

A modern REST API built with FastAPI and Poetry.

## Requirements

- Python 3.12+
- Poetry

## Installation

1. Install Poetry if you haven't already:
```bash
curl -sSL https://install.python-poetry.org | python3 -
```

2. Install dependencies:
```bash
poetry install
```

3. Start PostgreSQL database:
```bash
docker-compose up -d postgres
```

4. Run database migrations:
```bash
make db-upgrade
```

## Usage

### Run the API Development Server

```bash
make dev
# or
poetry run uvicorn luppa.api.main:app --reload
```

The API will be available at:
- **API**: http://localhost:8000
- **Interactive API docs (Swagger UI)**: http://localhost:8000/docs
- **Alternative API docs (ReDoc)**: http://localhost:8000/redoc

### Configuration

Copy the example environment file and configure as needed:

```bash
cp env.example .env
```

Edit `.env` with your settings (note: `.env` is gitignored).

## Development

### Running Tests

```bash
poetry run pytest
```

### Code Formatting

```bash
poetry run black .
```

### Linting

```bash
poetry run ruff check .
```

### Type Checking

```bash
poetry run mypy src/
```

### Pre-commit Hooks

```bash
poetry run pre-commit install
poetry run pre-commit run --all-files
```

### Database Management

```bash
# Create a new migration after changing models
make db-migrate msg="description of changes"

# Apply pending migrations
make db-upgrade

# Rollback last migration
make db-downgrade

# View migration history
make db-history
```

See [Database Documentation](docs/DATABASE.md) for detailed schema and usage.

## Project Structure

```
luppa/
├── src/luppa/
│   ├── api/
│   │   ├── routes/
│   │   │   ├── health.py           # Health check endpoints
│   │   │   └── items.py            # Example CRUD endpoints
│   │   ├── schemas/
│   │   │   └── item.py             # Pydantic models
│   │   └── main.py                 # FastAPI app
│   ├── core/
│   │   └── config.py               # Settings & configuration
│   ├── db/
│   │   ├── models/
│   │   │   ├── user.py             # User & UserSession models
│   │   │   ├── category.py         # Category models
│   │   │   ├── tag.py              # Tag models
│   │   │   ├── payment_method.py   # PaymentMethod model
│   │   │   ├── merchant.py         # Merchant model
│   │   │   └── expense.py          # Expense models
│   │   ├── base.py                 # SQLAlchemy Base
│   │   └── session.py              # Database session
│   ├── __init__.py
│   └── main.py
├── alembic/
│   ├── versions/                   # Migration files
│   ├── env.py                      # Alembic environment
│   └── script.py.mako             # Migration template
├── scripts/
│   └── init_db.py                  # Database initialization
├── tests/
│   ├── test_api.py                 # API tests
│   └── test_main.py
├── docs/
│   ├── API.md                      # API documentation
│   ├── API_AUTH.md                 # Authentication documentation
│   ├── DATABASE.md                 # Database documentation
│   └── SCHEMA_SUMMARY.md           # Database schema summary
├── docker-compose.yml              # PostgreSQL + pgAdmin
├── alembic.ini                     # Alembic configuration
├── env.example                     # Environment template
├── pyproject.toml
├── Makefile
├── QUICKSTART.md
└── README.md
```

## API Features

✅ **FastAPI** - Modern, fast web framework for building APIs
✅ **Pydantic v2** - Data validation using Python type annotations
✅ **Async/Await** - Asynchronous request handling
✅ **OpenAPI** - Automatic API documentation (Swagger UI & ReDoc)
✅ **JWT Authentication** - Secure token-based authentication
✅ **User Management** - Complete CRUD for users with auth
✅ **Session Management** - Refresh tokens and session tracking
✅ **Password Security** - Bcrypt hashing with automatic salt
✅ **CORS** - Configured CORS middleware
✅ **Type Hints** - Full type hint coverage
✅ **Testing** - Comprehensive API tests with TestClient
✅ **Configuration** - Environment-based settings with pydantic-settings
✅ **Validation** - Request/response validation
✅ **Error Handling** - Proper HTTP exceptions

## Tech Stack

- **FastAPI** `^0.115.0` - Web framework
- **Uvicorn** `^0.32.0` - ASGI server with hot reload
- **Pydantic** `^2.9.0` - Data validation
- **SQLAlchemy** `^2.0.35` - Async ORM
- **asyncpg** `^0.29.0` - PostgreSQL async driver
- **Alembic** `^1.13.0` - Database migrations
- **PostgreSQL** `16` - Production database
- **python-jose** - JWT authentication
- **passlib** - Password hashing
- **httpx** - HTTP client for testing

## License

MIT

