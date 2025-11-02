# Database Documentation

## Overview

Luppa uses **PostgreSQL** as the database with **SQLAlchemy 2.0** as the ORM and **Alembic** for migrations. The database is accessed asynchronously using **asyncpg**.

## Entity Relationship Diagram

```
┌──────────────┐
│    users     │
├──────────────┤
│ id (PK)      │◄──┐
│ email (UK)   │   │
│ password_hash│   │
│ full_name    │   │
│ is_active    │   │
│ created_at   │   │
└──────────────┘   │
       ▲           │
       │           │
       │ 1:N       │
       │           │
┌──────┴──────────┐│
│ user_sessions   ││
├─────────────────┤│
│ id (PK)         ││
│ user_id (FK)────┘│
│ refresh_token UK││
│ user_agent      ││
│ ip_address      ││
│ expires_at      ││
│ revoked_at      ││
│ created_at      ││
└─────────────────┘│
                   │
       ┌───────────┴────────────┬────────────────┬─────────────────┐
       │                        │                │                 │
       │ 1:N                    │ 1:N            │ 1:N             │ 1:N
       │                        │                │                 │
┌──────▼──────────┐   ┌─────────▼────────┐   ┌──▼──────────────┐ │
│   categories    │   │  payment_methods │   │    merchants    │ │
├─────────────────┤   ├──────────────────┤   ├─────────────────┤ │
│ id (PK)         │   │ id (PK)          │   │ id (PK)         │ │
│ user_id (FK)    │   │ user_id (FK)     │   │ user_id (FK)    │ │
│ parent_id (FK)  │   │ name (UK/user)   │   │ display_name    │ │
│ name            │   │ type             │   │ normalized_name │ │
│ kind            │   │ created_at       │   │ created_at      │ │
│ color           │   └──────────────────┘   └─────────────────┘ │
│ icon            │            │                       │          │
│ created_at      │            │                       │          │
└────────┬────────┘            │                       │          │
         │                     │                       │          │
         │ 1:N                 │ 1:N                   │ 1:N      │
         │                     │                       │          │
         │     ┌───────────────┴───────────────────────┴──────────┘
         │     │
         │     │              ┌─────────────┐
         └─────┼──────────────►   expenses  │
               │              ├─────────────┤
               │              │ id (PK)     │
               │              │ user_id (FK)│
               │              │ category_id │
               │              │ payment_method_id
               │              │ merchant_id │
               │              │ amount      │
               │              │ currency    │
               │              │ spent_at    │
               │              │ title       │
               │              │ notes       │
               │              │ photo_url   │
               │              │ geo_lat/lng │
               │              │ source      │
               │              │ source_msg_id
               │              │ raw_text    │
               │              │ nlp_confidence
               │              │ needs_review│
               │              │ created_at  │
               │              └──────┬──────┘
               │                     │
               │                     │ N:M
               │                     │
               │              ┌──────▼──────┐
               │              │ expense_tags│
               │              ├─────────────┤
               │              │ expense_id  │
               │              │ tag_id      │
               │              └──────┬──────┘
               │                     │
               │                     │
               │              ┌──────▼──────┐
               └──────────────►    tags     │
                              ├─────────────┤
                              │ id (PK)     │
                              │ user_id (FK)│
                              │ name (UK/user)
                              │ color       │
                              │ icon        │
                              │ created_at  │
                              └─────────────┘

   ┌──────────────────┐
   │ category_aliases │
   ├──────────────────┤
   │ id (PK)          │
   │ user_id (FK)     │──► nullable (global)
   │ alias            │
   │ category_id (FK) │──► categories.id
   │ created_at       │
   └──────────────────┘
```

## Database Schema

### Tables

#### users
Primary user table with authentication information.

- `id` (UUID, PK) - Primary key
- `email` (CITEXT, UK) - User email (case-insensitive, unique)
- `password_hash` (TEXT) - Hashed password
- `full_name` (TEXT) - User's full name
- `is_active` (BOOLEAN) - Account active status
- `created_at` (TIMESTAMPTZ) - Account creation timestamp

#### user_sessions
User authentication sessions for managing refresh tokens.

- `id` (UUID, PK) - Primary key
- `user_id` (UUID, FK) - References users.id
- `refresh_token` (TEXT, UK) - Unique refresh token
- `user_agent` (TEXT) - Browser/client user agent
- `ip_address` (INET) - IP address of the session
- `expires_at` (TIMESTAMPTZ) - Token expiration
- `revoked_at` (TIMESTAMPTZ) - Token revocation timestamp (nullable)
- `created_at` (TIMESTAMPTZ) - Session creation timestamp

#### categories
Expense/income categories with hierarchical support.

- `id` (UUID, PK) - Primary key
- `user_id` (UUID, FK) - References users.id
- `parent_id` (UUID, FK) - References categories.id (self-referential, nullable)
- `name` (TEXT) - Category name
- `kind` (TEXT) - Type: 'income' or 'expense'
- `color` (TEXT) - UI color (nullable)
- `icon` (TEXT) - UI icon (nullable)
- `created_at` (TIMESTAMPTZ) - Creation timestamp

#### category_aliases
Alternative names for categories to improve NLP matching.

- `id` (UUID, PK) - Primary key
- `user_id` (UUID, FK) - References users.id (nullable for global aliases)
- `alias` (TEXT) - Alternative name
- `category_id` (UUID, FK) - References categories.id
- `created_at` (TIMESTAMPTZ) - Creation timestamp

#### tags
Tags for organizing expenses (many-to-many with expenses).

- `id` (UUID, PK) - Primary key
- `user_id` (UUID, FK) - References users.id
- `name` (TEXT) - Tag name (unique per user)
- `color` (TEXT) - UI color (nullable)
- `icon` (TEXT) - UI icon (nullable)
- `created_at` (TIMESTAMPTZ) - Creation timestamp

**Constraints:**
- Unique: (user_id, name)

#### payment_methods
Payment methods used for expenses.

- `id` (UUID, PK) - Primary key
- `user_id` (UUID, FK) - References users.id
- `name` (TEXT) - Payment method name (unique per user)
- `type` (TEXT) - Type: 'card', 'cash', 'transfer', etc.
- `created_at` (TIMESTAMPTZ) - Creation timestamp

**Constraints:**
- Unique: (user_id, name)

#### merchants
Merchants/stores where expenses were made.

- `id` (UUID, PK) - Primary key
- `user_id` (UUID, FK) - References users.id
- `display_name` (TEXT) - Display name
- `normalized_name` (TEXT) - Normalized name for matching (unique per user)
- `created_at` (TIMESTAMPTZ) - Creation timestamp

**Constraints:**
- Unique: (user_id, normalized_name)

#### expenses
Main expense tracking table.

- `id` (UUID, PK) - Primary key
- `user_id` (UUID, FK) - References users.id
- `category_id` (UUID, FK) - References categories.id (nullable)
- `payment_method_id` (UUID, FK) - References payment_methods.id (nullable)
- `merchant_id` (UUID, FK) - References merchants.id (nullable)
- `amount` (NUMERIC(14,2)) - Amount (negative for expenses, positive for income)
- `currency` (TEXT) - Currency code (default: 'USD')
- `spent_at` (TIMESTAMPTZ) - When the expense occurred
- `title` (TEXT) - Expense title (nullable)
- `notes` (TEXT) - Additional notes (nullable)
- `photo_url` (TEXT) - Receipt photo URL (nullable)
- `geo_lat` (NUMERIC(10,8)) - Latitude (nullable)
- `geo_lng` (NUMERIC(11,8)) - Longitude (nullable)
- `source` (TEXT) - Source of entry: 'whatsapp', 'manual', 'api' (nullable)
- `source_message_id` (TEXT, UK) - Unique source message ID (nullable)
- `raw_text` (TEXT) - Original text from NLP (nullable)
- `nlp_confidence` (NUMERIC(5,4)) - NLP confidence score (nullable)
- `needs_review` (BOOLEAN) - Flag for manual review
- `created_at` (TIMESTAMPTZ) - Creation timestamp

#### expense_tags
Association table for many-to-many relationship between expenses and tags.

- `expense_id` (UUID, PK, FK) - References expenses.id
- `tag_id` (UUID, PK, FK) - References tags.id

**Constraints:**
- Composite Primary Key: (expense_id, tag_id)

## Setup

### 1. Start PostgreSQL

Using Docker Compose (recommended):

```bash
docker-compose up -d postgres
```

Or install PostgreSQL locally.

### 2. Install Dependencies

```bash
poetry install
```

### 3. Configure Database URL

Edit `.env`:

```env
DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/luppa
```

### 4. Create Initial Migration

```bash
# Generate migration
poetry run alembic revision --autogenerate -m "Initial schema"

# Apply migration
poetry run alembic upgrade head
```

Or use Makefile:

```bash
make db-migrate msg="Initial schema"
make db-upgrade
```

## Migration Commands

```bash
# Create a new migration
make db-migrate msg="description of changes"

# Apply all pending migrations
make db-upgrade

# Rollback one migration
make db-downgrade

# Reset database (downgrade all, then upgrade)
make db-reset

# Show migration history
make db-history

# Show current migration version
make db-current
```

## Database Access in Code

### Using Dependency Injection

```python
from sqlalchemy.ext.asyncio import AsyncSession
from myproject.db import get_db

@router.get("/items")
async def get_items(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Item))
    items = result.scalars().all()
    return items
```

### Direct Session Usage

```python
from myproject.db import async_session_maker

async with async_session_maker() as session:
    result = await session.execute(select(User).where(User.email == "user@example.com"))
    user = result.scalar_one_or_none()
```

## Data Types

### PostgreSQL-specific types used:

- **UUID** - For all IDs (using `gen_random_uuid()`)
- **CITEXT** - Case-insensitive text (for emails)
- **INET** - IP addresses
- **TIMESTAMPTZ** - Timestamps with timezone
- **NUMERIC** - Precise decimal numbers

## Best Practices

1. **Always use async/await** with database operations
2. **Use transactions** for multi-step operations
3. **Index foreign keys** for better performance
4. **Use UUIDs** instead of integers for IDs
5. **Store timestamps** in UTC (TIMESTAMPTZ handles this)
6. **Validate data** with Pydantic schemas before DB operations
7. **Use migrations** for all schema changes

## Common Queries

### Create a user

```python
from myproject.db.models import User
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

user = User(
    email="user@example.com",
    password_hash=pwd_context.hash("password123"),
    full_name="John Doe"
)
session.add(user)
await session.commit()
await session.refresh(user)
```

### Create an expense

```python
from myproject.db.models import Expense
from decimal import Decimal
from datetime import datetime

expense = Expense(
    user_id=user.id,
    amount=Decimal("-50.00"),  # Negative for expense
    currency="USD",
    spent_at=datetime.utcnow(),
    title="Groceries",
    source="whatsapp"
)
session.add(expense)
await session.commit()
```

### Query with relationships

```python
from sqlalchemy import select
from sqlalchemy.orm import selectinload

# Load expenses with their category and tags
stmt = (
    select(Expense)
    .options(
        selectinload(Expense.category),
        selectinload(Expense.tags)
    )
    .where(Expense.user_id == user_id)
    .order_by(Expense.spent_at.desc())
    .limit(10)
)
result = await session.execute(stmt)
expenses = result.scalars().all()
```

## pgAdmin Access

If using Docker Compose, pgAdmin is available at:

- URL: http://localhost:5050
- Email: admin@myproject.local
- Password: admin

Add server connection:
- Host: postgres (or localhost if accessing from host machine)
- Port: 5432
- Username: postgres
- Password: postgres
- Database: luppa

