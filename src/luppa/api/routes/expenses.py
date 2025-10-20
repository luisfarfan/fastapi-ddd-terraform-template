"""Expense endpoints."""

import math
import uuid
from datetime import date, datetime, timedelta
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import and_, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from luppa.api.deps import CurrentUser
from luppa.api.schemas.expense import (
    CategoryInfo,
    ExpenseDetailResponse,
    ExpenseFilters,
    ExpenseFromText,
    ExpenseListItem,
    ExpenseListResponse,
    ExpenseResponse,
    ExpenseStats,
    GPTExtractionResponse,
    MerchantInfo,
    PaymentMethodInfo,
)
from luppa.db import get_db
from luppa.db.models import Category, Expense, Merchant, PaymentMethod
from luppa.services.expense_service import create_expense_from_gpt_data
from luppa.services.openai_service import extract_expense_data_from_text

router = APIRouter()


@router.post("/from-text", response_model=ExpenseResponse, status_code=status.HTTP_201_CREATED)
async def create_expense_from_text(
    data: ExpenseFromText,
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db),
) -> dict:
    """Create an expense from natural language text using ChatGPT.

    This endpoint:
    1. Sends the text to ChatGPT to extract structured data
    2. Automatically finds or creates the merchant
    3. Automatically finds or creates the category (using aliases)
    4. Creates the expense with all extracted data

    Args:
        data: Text input with the expense description.
        current_user: Current authenticated user.
        db: Database session.

    Returns:
        Created expense with all related data.

    Example:
        Input: "Hoy cené pollo a la brasa en Pardo's Chicken y me costó 50 soles"

        ChatGPT extracts:
        - merchant: "Pardo's Chicken"
        - category: "Comida/Restaurantes" (via alias "pollo a la brasa")
        - amount: 50
        - currency: PEN

        API creates:
        - Merchant if doesn't exist
        - Category if doesn't exist
        - Expense with all data linked
    """
    try:
        # Step 1: Extract data using ChatGPT (pass db for category cache)
        gpt_data = await extract_expense_data_from_text(data.text, current_user.email, db)

        # Check for errors
        if "error" in gpt_data:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Error processing text: {gpt_data['error']}",
            )
        
        # Check if the text is a valid expense
        if not gpt_data.get("is_valid_expense", True):
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail={
                    "message": "El texto no describe un gasto o ingreso válido",
                    "reason": gpt_data.get("reason", "Texto no relacionado con finanzas"),
                    "suggestion": "Intenta describir un gasto, por ejemplo: 'Hoy comí en un restaurante, 50 soles'",
                    "raw_text": data.text,
                },
            )

        # Step 2: Create expense (this handles merchant and category creation)
        expense = await create_expense_from_gpt_data(db, current_user.id, gpt_data)

        await db.commit()

        # Step 3: Reload expense with relationships using selectinload
        from luppa.db.models import Expense

        stmt = (
            select(Expense)
            .options(
                selectinload(Expense.merchant),
                selectinload(Expense.category).selectinload(Category.parent),
            )
            .where(Expense.id == expense.id)
        )
        result = await db.execute(stmt)
        expense = result.scalar_one()

        # Build response
        merchant_info = None
        if expense.merchant:
            merchant_info = MerchantInfo(
                id=expense.merchant.id,
                display_name=expense.merchant.display_name,
                normalized_name=expense.merchant.normalized_name,
            )

        category_info = None
        if expense.category:
            # Parent is already loaded via selectinload
            parent_name = expense.category.parent.name if expense.category.parent else None
            full_path = f"{parent_name}/{expense.category.name}" if parent_name else expense.category.name

            category_info = CategoryInfo(
                id=expense.category.id,
                name=expense.category.name,
                parent_name=parent_name,
                full_path=full_path,
                icon=expense.category.icon,
            )

        return {
            "id": expense.id,
            "amount": expense.amount,
            "currency": expense.currency,
            "spent_at": expense.spent_at,
            "title": expense.title,
            "notes": expense.notes,
            "merchant": merchant_info,
            "category": category_info,
            "raw_text": expense.raw_text,
            "nlp_confidence": expense.nlp_confidence,
            "needs_review": expense.needs_review,
            "source": expense.source,
            "created_at": expense.created_at,
        }

    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error creating expense: {str(e)}",
        )


@router.post("/from-text/extract", response_model=GPTExtractionResponse)
async def extract_expense_data(
    data: ExpenseFromText,
    current_user: CurrentUser,
) -> dict:
    """Extract expense data from text using ChatGPT WITHOUT creating the expense.

    This is useful for:
    - Previewing what ChatGPT extracted
    - Testing the extraction
    - Allowing user to review before creating

    Args:
        data: Text input with the expense description.
        current_user: Current authenticated user.

    Returns:
        Extracted data from ChatGPT.
    """
    gpt_data = await extract_expense_data_from_text(data.text, current_user.email)

    if "error" in gpt_data:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error extracting data: {gpt_data['error']}",
        )

    return gpt_data

