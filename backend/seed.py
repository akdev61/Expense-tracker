#!/usr/bin/env python3
"""
Seed script — populates the DB with a demo user and sample expenses.
Run: docker compose exec backend python seed.py
"""
import asyncio
from datetime import datetime, timedelta
import random
from app.db.database import AsyncSessionLocal, engine, Base
from app.models.user import User
from app.models.expense import Expense
from app.core.security import hash_password

SAMPLE_EXPENSES = [
    ("Grocery Shopping", "Weekly groceries", 85.50, "Food & Dining", "Debit Card"),
    ("Uber to Office", "Morning commute", 12.00, "Transport", "Credit Card"),
    ("Netflix Subscription", "Monthly streaming", 15.99, "Utilities", "Credit Card"),
    ("Restaurant Dinner", "Team dinner", 78.00, "Food & Dining", "Credit Card"),
    ("Coffee Shop", "Morning coffee", 5.50, "Food & Dining", "Cash"),
    ("Electricity Bill", "Monthly bill", 65.00, "Utilities", "Bank Transfer"),
    ("Gym Membership", "Monthly fee", 40.00, "Health & Medical", "Credit Card"),
    ("Amazon Purchase", "Office supplies", 45.00, "Shopping", "Credit Card"),
    ("Doctor Visit", "Annual checkup", 120.00, "Health & Medical", "Cash"),
    ("Movie Tickets", "Weekend movie", 24.00, "Entertainment", "Debit Card"),
    ("Flight Ticket", "Business trip", 350.00, "Travel", "Credit Card"),
    ("Hotel Stay", "Business trip hotel", 180.00, "Travel", "Credit Card"),
    ("Online Course", "Python advanced", 29.99, "Education", "Credit Card"),
    ("Monthly Rent", "Apartment rent", 800.00, "Housing & Rent", "Bank Transfer"),
    ("Haircut", "Monthly salon", 30.00, "Personal Care", "Cash"),
    ("Pizza Delivery", "Friday night", 22.00, "Food & Dining", "Credit Card"),
    ("Bus Pass", "Monthly transit", 55.00, "Transport", "Debit Card"),
    ("Pharmacy", "Medicines", 35.00, "Health & Medical", "Cash"),
    ("Books", "Programming books", 60.00, "Education", "Credit Card"),
    ("Gym Protein", "Supplements", 45.00, "Health & Medical", "Debit Card"),
]


async def seed():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with AsyncSessionLocal() as db:
        # Create demo user
        demo_user = User(
            email="demo@expenseai.com",
            username="demo",
            hashed_password=hash_password("demo123"),
            full_name="Demo User",
        )
        db.add(demo_user)
        await db.commit()
        await db.refresh(demo_user)
        print(f"✅ Created user: demo / demo123")

        # Add expenses spread across last 3 months
        now = datetime.now()
        for i, (title, desc, amount, category, payment) in enumerate(SAMPLE_EXPENSES * 2):
            days_ago = random.randint(0, 90)
            expense = Expense(
                user_id=demo_user.id,
                title=title,
                description=desc,
                amount=round(amount * random.uniform(0.85, 1.15), 2),
                category=category,
                date=now - timedelta(days=days_ago),
                payment_method=payment,
            )
            db.add(expense)

        await db.commit()
        print(f"✅ Created {len(SAMPLE_EXPENSES) * 2} sample expenses")
        print("🚀 Seed complete! Login: demo / demo123")


if __name__ == "__main__":
    asyncio.run(seed())
