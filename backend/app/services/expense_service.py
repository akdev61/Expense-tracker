from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_, extract
from typing import Optional, List
from datetime import datetime

from app.models.expense import Expense, Budget
from app.schemas.expense import ExpenseCreate, ExpenseUpdate, ExpenseFilter
from app.utils.categorizer import categorize_expense


# ── Expense CRUD ─────────────────────────────────────────────────────────────

async def create_expense(db: AsyncSession, user_id: int, data: ExpenseCreate) -> Expense:
    category = data.category or categorize_expense(data.title, data.description)
    expense = Expense(
        user_id=user_id,
        title=data.title,
        description=data.description,
        amount=data.amount,
        category=category,
        date=data.date,
        payment_method=data.payment_method,
        tags=data.tags,
    )
    db.add(expense)
    await db.commit()
    await db.refresh(expense)
    return expense


async def get_expenses(
    db: AsyncSession,
    user_id: int,
    filters: Optional[ExpenseFilter] = None,
    skip: int = 0,
    limit: int = 100,
) -> List[Expense]:
    query = select(Expense).where(Expense.user_id == user_id)

    if filters:
        if filters.start_date:
            query = query.where(Expense.date >= filters.start_date)
        if filters.end_date:
            query = query.where(Expense.date <= filters.end_date)
        if filters.category:
            query = query.where(Expense.category == filters.category)
        if filters.min_amount is not None:
            query = query.where(Expense.amount >= filters.min_amount)
        if filters.max_amount is not None:
            query = query.where(Expense.amount <= filters.max_amount)
        if filters.payment_method:
            query = query.where(Expense.payment_method == filters.payment_method)

    query = query.order_by(Expense.date.desc()).offset(skip).limit(limit)
    result = await db.execute(query)
    return result.scalars().all()


async def get_expense_by_id(db: AsyncSession, expense_id: int, user_id: int) -> Optional[Expense]:
    result = await db.execute(
        select(Expense).where(Expense.id == expense_id, Expense.user_id == user_id)
    )
    return result.scalar_one_or_none()


async def update_expense(
    db: AsyncSession, expense_id: int, user_id: int, data: ExpenseUpdate
) -> Optional[Expense]:
    expense = await get_expense_by_id(db, expense_id, user_id)
    if not expense:
        return None

    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(expense, field, value)

    # Re-categorize if title changed and no explicit category
    if "title" in update_data and "category" not in update_data:
        expense.category = categorize_expense(
            expense.title, expense.description
        )

    await db.commit()
    await db.refresh(expense)
    return expense


async def delete_expense(db: AsyncSession, expense_id: int, user_id: int) -> bool:
    expense = await get_expense_by_id(db, expense_id, user_id)
    if not expense:
        return False
    await db.delete(expense)
    await db.commit()
    return True


# ── Analytics ────────────────────────────────────────────────────────────────

async def get_expense_summary(
    db: AsyncSession, user_id: int, year: Optional[int] = None, month: Optional[int] = None
) -> dict:
    query = select(Expense).where(Expense.user_id == user_id)
    if year:
        query = query.where(extract("year", Expense.date) == year)
    if month:
        query = query.where(extract("month", Expense.date) == month)

    result = await db.execute(query)
    expenses = result.scalars().all()

    total = sum(e.amount for e in expenses)
    by_category: dict[str, float] = {}
    by_month: dict[str, float] = {}

    for e in expenses:
        by_category[e.category] = round(by_category.get(e.category, 0) + e.amount, 2)
        month_key = e.date.strftime("%Y-%m")
        by_month[month_key] = round(by_month.get(month_key, 0) + e.amount, 2)

    return {
        "total": round(total, 2),
        "count": len(expenses),
        "by_category": dict(sorted(by_category.items(), key=lambda x: x[1], reverse=True)),
        "by_month": dict(sorted(by_month.items())),
    }


async def get_recent_expenses_text(db: AsyncSession, user_id: int, limit: int = 50) -> str:
    """Serialise recent expenses as plain text for LLM context."""
    result = await db.execute(
        select(Expense)
        .where(Expense.user_id == user_id)
        .order_by(Expense.date.desc())
        .limit(limit)
    )
    expenses = result.scalars().all()
    if not expenses:
        return "No expenses found."

    lines = ["Date | Title | Amount | Category | Payment"]
    for e in expenses:
        lines.append(
            f"{e.date.strftime('%Y-%m-%d')} | {e.title} | ${e.amount:.2f} | {e.category} | {e.payment_method or 'N/A'}"
        )
    return "\n".join(lines)


# ── Budget CRUD ───────────────────────────────────────────────────────────────

async def create_budget(db: AsyncSession, user_id: int, category: str,
                        monthly_limit: float, month: int, year: int) -> Budget:
    budget = Budget(
        user_id=user_id, category=category,
        monthly_limit=monthly_limit, month=month, year=year
    )
    db.add(budget)
    await db.commit()
    await db.refresh(budget)
    return budget


async def get_budgets(db: AsyncSession, user_id: int, month: int, year: int) -> List[Budget]:
    result = await db.execute(
        select(Budget).where(
            Budget.user_id == user_id,
            Budget.month == month,
            Budget.year == year,
        )
    )
    return result.scalars().all()


async def get_budget_status(db: AsyncSession, user_id: int, month: int, year: int) -> List[dict]:
    budgets = await get_budgets(db, user_id, month, year)
    statuses = []
    for budget in budgets:
        result = await db.execute(
            select(func.sum(Expense.amount)).where(
                Expense.user_id == user_id,
                Expense.category == budget.category,
                extract("month", Expense.date) == month,
                extract("year", Expense.date) == year,
            )
        )
        spent = result.scalar() or 0.0
        statuses.append({
            "budget": budget,
            "spent": round(spent, 2),
            "remaining": round(budget.monthly_limit - spent, 2),
            "percentage_used": round((spent / budget.monthly_limit) * 100, 1) if budget.monthly_limit else 0,
        })
    return statuses
