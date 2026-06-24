# 💸 Personal Expense Tracker AI

A production-ready, full-stack expense management application with **AI-powered financial insights** powered by Google Gemini.

## ✨ Features

| Feature | Details |
|---|---|
| 🔐 **Auth** | JWT-based register/login with isolated user data |
| 💰 **Expense CRUD** | Add, view, edit, delete expenses with full filtering |
| 🤖 **Auto-categorization** | Rule-based smart classifier (13 categories) |
| 📊 **Analytics Dashboard** | Category breakdown, monthly trends, spending patterns |
| 🎯 **Budget Tracking** | Set monthly budgets with visual progress indicators |
| 🧠 **AI Insights** | Ask natural-language questions about your spending |
| 🔍 **Smart Filters** | Filter by date range, category, amount, payment method |

## 🏗️ Tech Stack

```
Frontend      Streamlit + Plotly
Backend       FastAPI + async SQLAlchemy
Database      PostgreSQL 16
Migrations    Alembic
Auth          JWT (python-jose + passlib/bcrypt)
AI            Google Gemini 1.5 Flash
Deployment    Docker Compose
```


## 🛠️ Development

### Prerequisites
- Python 3.12
- PostgreSQL running locally

### 1. Database
```bash
psql postgres -c "CREATE USER expense_user WITH PASSWORD 'expense_pass';"
psql postgres -c "CREATE DATABASE expense_tracker OWNER expense_user;"
```

### 2. Backend
```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pip install "pydantic[email]" "bcrypt==4.0.1"

export GEMINI_API_KEY=your_key_here
cd ..
export PYTHONPATH=backend
alembic upgrade head

cd backend
python -m uvicorn app.main:app --reload
```

### 3. Frontend
```bash
cd frontend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
pip install plotly

python -m streamlit run app.py
```
