"""HTTP client wrapper for the FastAPI backend."""
import os
import requests
import streamlit as st
from typing import Optional

API_BASE = os.getenv("API_BASE_URL", "http://localhost:8000")


def _headers() -> dict:
    token = st.session_state.get("token")
    return {"Authorization": f"Bearer {token}"} if token else {}


def _handle(resp: requests.Response) -> dict | list | None:
    if resp.status_code in (200, 201):
        return resp.json()
    if resp.status_code == 204:
        return True
    try:
        detail = resp.json().get("detail", resp.text)
    except Exception:
        detail = resp.text
    st.error(f"API Error {resp.status_code}: {detail}")
    return None


# ── Auth ──────────────────────────────────────────────────────────────────────

def register(email: str, username: str, password: str, full_name: str = "") -> Optional[dict]:
    resp = requests.post(
        f"{API_BASE}/api/auth/register",
        json={"email": email, "username": username, "password": password, "full_name": full_name},
    )
    return _handle(resp)


def login(username: str, password: str) -> Optional[dict]:
    resp = requests.post(
        f"{API_BASE}/api/auth/login",
        json={"username": username, "password": password},
    )
    return _handle(resp)


def get_me() -> Optional[dict]:
    resp = requests.get(f"{API_BASE}/api/auth/me", headers=_headers())
    return _handle(resp)


# ── Expenses ──────────────────────────────────────────────────────────────────

def create_expense(data: dict) -> Optional[dict]:
    resp = requests.post(f"{API_BASE}/api/expenses/", json=data, headers=_headers())
    return _handle(resp)


def list_expenses(params: dict = {}) -> list:
    resp = requests.get(f"{API_BASE}/api/expenses/", params=params, headers=_headers())
    result = _handle(resp)
    return result if isinstance(result, list) else []


def get_expense_summary(year=None, month=None) -> dict:
    params = {}
    if year:
        params["year"] = year
    if month:
        params["month"] = month
    resp = requests.get(f"{API_BASE}/api/expenses/summary", params=params, headers=_headers())
    result = _handle(resp)
    return result or {"total": 0, "count": 0, "by_category": {}, "by_month": {}}


def update_expense(expense_id: int, data: dict) -> Optional[dict]:
    resp = requests.put(f"{API_BASE}/api/expenses/{expense_id}", json=data, headers=_headers())
    return _handle(resp)


def delete_expense(expense_id: int) -> bool:
    resp = requests.delete(f"{API_BASE}/api/expenses/{expense_id}", headers=_headers())
    return resp.status_code == 204


def ask_ai(question: str) -> str:
    resp = requests.post(
        f"{API_BASE}/api/expenses/ai/insight",
        json={"question": question},
        headers=_headers(),
    )
    result = _handle(resp)
    return result.get("answer", "") if result else "Could not get AI response."


def get_ai_summary() -> str:
    resp = requests.get(f"{API_BASE}/api/expenses/ai/summary", headers=_headers())
    result = _handle(resp)
    return result.get("summary", "") if result else "Could not get AI summary."


# ── Budgets ───────────────────────────────────────────────────────────────────

def create_budget(data: dict) -> Optional[dict]:
    resp = requests.post(f"{API_BASE}/api/budgets/", json=data, headers=_headers())
    return _handle(resp)


def get_budget_status(month: int, year: int) -> list:
    resp = requests.get(
        f"{API_BASE}/api/budgets/status",
        params={"month": month, "year": year},
        headers=_headers(),
    )
    result = _handle(resp)
    return result if isinstance(result, list) else []
