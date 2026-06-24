from pydantic import BaseModel, field_validator
from datetime import datetime
from typing import Optional, List
from app.models.expense import ExpenseCategory


class ExpenseCreate(BaseModel):
    title: str
    description: Optional[str] = None
    amount: float
    category: Optional[str] = None   # if None, auto-categorize
    date: datetime
    payment_method: Optional[str] = "Cash"
    tags: Optional[str] = None

    @field_validator("amount")
    @classmethod
    def amount_must_be_positive(cls, v):
        if v <= 0:
            raise ValueError("Amount must be positive")
        return round(v, 2)


class ExpenseUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    amount: Optional[float] = None
    category: Optional[str] = None
    date: Optional[datetime] = None
    payment_method: Optional[str] = None
    tags: Optional[str] = None


class ExpenseOut(BaseModel):
    id: int
    user_id: int
    title: str
    description: Optional[str]
    amount: float
    category: str
    date: datetime
    payment_method: Optional[str]
    tags: Optional[str]
    created_at: datetime

    model_config = {"from_attributes": True}


class ExpenseFilter(BaseModel):
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    category: Optional[str] = None
    min_amount: Optional[float] = None
    max_amount: Optional[float] = None
    payment_method: Optional[str] = None


class ExpenseSummary(BaseModel):
    total: float
    count: int
    by_category: dict
    by_month: dict


class BudgetCreate(BaseModel):
    category: str
    monthly_limit: float
    month: int
    year: int

    @field_validator("monthly_limit")
    @classmethod
    def limit_must_be_positive(cls, v):
        if v <= 0:
            raise ValueError("Budget limit must be positive")
        return round(v, 2)


class BudgetOut(BaseModel):
    id: int
    user_id: int
    category: str
    monthly_limit: float
    month: int
    year: int
    created_at: datetime

    model_config = {"from_attributes": True}


class BudgetStatus(BaseModel):
    budget: BudgetOut
    spent: float
    remaining: float
    percentage_used: float


class AIInsightRequest(BaseModel):
    question: str
