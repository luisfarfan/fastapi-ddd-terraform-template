"""FastAPI application."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from myproject.api.routes import (
    auth,
    categories,
    expenses,
    health,
    merchants,
    onboarding,
    setup,
    users,
    version,
)
from myproject.core.config import settings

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
app.include_router(health.router, prefix="/api/v1")
app.include_router(version.router, prefix="/api/v1")
app.include_router(auth.router, prefix="/api/v1/auth")
app.include_router(users.router, prefix="/api/v1/users")
app.include_router(onboarding.router, prefix="/api/v1/onboarding")
app.include_router(setup.router, prefix="/api/v1")
app.include_router(categories.router, prefix="/api/v1")
app.include_router(merchants.router, prefix="/api/v1")
app.include_router(expenses.router, prefix="/api/v1/expenses")


@app.get("/")
async def root() -> dict[str, str]:
    """Root endpoint."""
    return {"message": "Welcome to API", "docs": "/docs"}
