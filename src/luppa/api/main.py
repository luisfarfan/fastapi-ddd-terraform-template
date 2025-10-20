"""FastAPI application."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from luppa.api.routes import (
    auth,
    categories,
    expenses,
    expenses_mobile,
    health,
    items,
    merchants,
    setup,
    users,
    version,
)

from luppa.core.config import settings

app = FastAPI(
    title=settings.api_title,
    description="Personal Finance API with AI - Expense tracking with ChatGPT integration",
    version=settings.api_version,
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS middleware configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(health.router, prefix="/api/v1", tags=["health"])
app.include_router(version.router, prefix="/api/v1", tags=["version"])
app.include_router(auth.router, prefix="/api/v1/auth", tags=["authentication"])
app.include_router(users.router, prefix="/api/v1/users", tags=["users"])
app.include_router(setup.router, prefix="/api/v1", tags=["setup"])
app.include_router(categories.router, prefix="/api/v1", tags=["categories"])
app.include_router(merchants.router, prefix="/api/v1", tags=["merchants"])
app.include_router(expenses.router, prefix="/api/v1/expenses", tags=["expenses"])
app.include_router(
    expenses_mobile.router, prefix="/api/v1/mobile/expenses", tags=["mobile", "expenses"]
)
app.include_router(items.router, prefix="/api/v1", tags=["items"])


@app.get("/")
async def root() -> dict[str, str]:
    """Root endpoint."""
    return {"message": "Welcome to Luppa API", "docs": "/docs"}
