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

## 🚀 Quick Start

### 1. Clone and configure

```bash
git clone <repo>
cd expense-tracker
cp .env.example .env
```

Edit `.env` and set your Gemini API key:
```env
GEMINI_API_KEY=your_key_here  # https://aistudio.google.com/app/apikey
```

### 2. Start services

```bash
docker compose up --build
```

| Service | URL |
|---|---|
| Streamlit UI | http://localhost:8501 |
| FastAPI Docs | http://localhost:8000/docs |
| API Health | http://localhost:8000/health |

### 3. Seed demo data (optional)

```bash
docker compose exec backend python seed.py
# Login: demo / demo123
```

## 📁 Project Structure

```
expense-tracker/
├── docker-compose.yml
├── .env.example
├── alembic/                    # Database migrations
│   ├── env.py
│   └── versions/
│       └── 0001_initial_schema.py
├── backend/
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── seed.py
│   └── app/
│       ├── main.py             # FastAPI app entry point
│       ├── core/
│       │   ├── config.py       # Settings (pydantic-settings)
│       │   └── security.py     # JWT + password hashing
│       ├── db/
│       │   └── database.py     # Async SQLAlchemy engine
│       ├── models/
│       │   ├── user.py         # User ORM model
│       │   └── expense.py      # Expense + Budget ORM models
│       ├── schemas/
│       │   ├── user.py         # Pydantic request/response schemas
│       │   └── expense.py      # Expense schemas + filters
│       ├── services/
│       │   ├── user_service.py    # User DB operations
│       │   ├── expense_service.py # Expense CRUD + analytics
│       │   └── ai_service.py      # Gemini AI integration
│       ├── api/routes/
│       │   ├── auth.py         # /api/auth/* endpoints
│       │   └── expenses.py     # /api/expenses/* + /api/budgets/*
│       └── utils/
│           └── categorizer.py  # Rule-based expense categorizer
└── frontend/
    ├── Dockerfile
    ├── requirements.txt
    ├── api_client.py           # HTTP client wrapper
    └── app.py                  # Streamlit multi-page UI
```

## 🔌 API Endpoints

### Auth
| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/auth/register` | Register new user |
| POST | `/api/auth/login` | Login, returns JWT |
| GET | `/api/auth/me` | Get current user |

### Expenses
| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/expenses/` | List with filters |
| POST | `/api/expenses/` | Create expense |
| GET | `/api/expenses/{id}` | Get single expense |
| PUT | `/api/expenses/{id}` | Update expense |
| DELETE | `/api/expenses/{id}` | Delete expense |
| GET | `/api/expenses/summary` | Analytics summary |
| POST | `/api/expenses/ai/insight` | Ask AI a question |
| GET | `/api/expenses/ai/summary` | Auto AI summary |

### Budgets
| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/budgets/` | Set a budget |
| GET | `/api/budgets/status` | Budget vs. actual |

## 🧠 AI Capabilities

The AI assistant can answer questions like:

- "Where did I spend the most this month?"
- "Summarize my expenses and suggest savings"
- "Which category should I cut back on?"
- "How much did I spend on food last week?"
- "Compare my spending this month vs last month"

The AI receives your last 50 expenses as context and responds with actionable, data-driven insights.

## 🛠️ Development

### Run backend locally (without Docker)

```bash
cd backend
pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --reload
```

### Run frontend locally

```bash
cd frontend
pip install -r requirements.txt
API_BASE_URL=http://localhost:8000 streamlit run app.py
```

### Generate new migration

```bash
docker compose exec backend alembic revision --autogenerate -m "description"
docker compose exec backend alembic upgrade head
```

## 🚀 Local Setup (Without Docker)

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
python -m uvicorn app.main:app --host 0.0.0.0 --port 8005 --reload
```

### 3. Frontend
```bash
cd frontend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
pip install plotly

API_BASE_URL=http://localhost:8005 python -m streamlit run app.py
```

### 4. Open
- UI → http://localhost:8501
- API Docs → http://localhost:8005/docs

Add these commands to the README to run locally without Docker.

## 🔐 Security Notes

- Passwords hashed with bcrypt
- JWT tokens expire in 60 minutes (configurable)
- All expense endpoints require authentication
- User data is fully isolated (no cross-user access)
- Change `SECRET_KEY` in production!
