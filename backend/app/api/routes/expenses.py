from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional, List
from datetime import datetime

from app.db.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.schemas.expense import (
    ExpenseCreate, ExpenseUpdate, ExpenseOut, ExpenseFilter, AIInsightRequest,
    BudgetCreate, BudgetOut, BudgetStatus,
)
from app.services import expense_service, ai_service

router = APIRouter(prefix="/api/expenses", tags=["Expenses"])


@router.post("/", response_model=ExpenseOut, status_code=status.HTTP_201_CREATED)
async def create_expense(
    data: ExpenseCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return await expense_service.create_expense(db, current_user.id, data)


@router.get("/", response_model=List[ExpenseOut])
async def list_expenses(
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    category: Optional[str] = Query(None),
    min_amount: Optional[float] = Query(None),
    max_amount: Optional[float] = Query(None),
    payment_method: Optional[str] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    filters = ExpenseFilter(
        start_date=start_date, end_date=end_date, category=category,
        min_amount=min_amount, max_amount=max_amount, payment_method=payment_method,
    )
    return await expense_service.get_expenses(db, current_user.id, filters, skip, limit)


@router.get("/summary")
async def expense_summary(
    year: Optional[int] = Query(None),
    month: Optional[int] = Query(None),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return await expense_service.get_expense_summary(db, current_user.id, year, month)


@router.get("/{expense_id}", response_model=ExpenseOut)
async def get_expense(
    expense_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    expense = await expense_service.get_expense_by_id(db, expense_id, current_user.id)
    if not expense:
        raise HTTPException(status_code=404, detail="Expense not found")
    return expense


@router.put("/{expense_id}", response_model=ExpenseOut)
async def update_expense(
    expense_id: int,
    data: ExpenseUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    expense = await expense_service.update_expense(db, expense_id, current_user.id, data)
    if not expense:
        raise HTTPException(status_code=404, detail="Expense not found")
    return expense


@router.delete("/{expense_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_expense(
    expense_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    deleted = await expense_service.delete_expense(db, expense_id, current_user.id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Expense not found")


# ── AI Insights ───────────────────────────────────────────────────────────────

@router.post("/ai/insight")
async def ai_insight(
    req: AIInsightRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    context = await expense_service.get_recent_expenses_text(db, current_user.id)
    answer = await ai_service.get_ai_insight(req.question, context, current_user.username)
    return {"question": req.question, "answer": answer}


@router.get("/ai/summary")
async def ai_summary(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    context = await expense_service.get_recent_expenses_text(db, current_user.id)
    summary = await ai_service.get_spending_summary_insight(context, current_user.username)
    return {"summary": summary}


# ── Budgets ───────────────────────────────────────────────────────────────────

budget_router = APIRouter(prefix="/api/budgets", tags=["Budgets"])


@budget_router.post("/", response_model=BudgetOut, status_code=status.HTTP_201_CREATED)
async def create_budget(
    data: BudgetCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return await expense_service.create_budget(
        db, current_user.id, data.category, data.monthly_limit, data.month, data.year
    )


@budget_router.get("/status")
async def budget_status(
    month: int = Query(..., ge=1, le=12),
    year: int = Query(...),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return await expense_service.get_budget_status(db, current_user.id, month, year)
