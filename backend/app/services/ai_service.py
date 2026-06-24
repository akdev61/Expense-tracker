"""
LLM-powered financial insights using Google Gemini.
"""
import google.generativeai as genai
from app.core.config import settings

_model = None


def _get_model():
    global _model
    if _model is None:
        if not settings.GEMINI_API_KEY:
            raise ValueError("GEMINI_API_KEY is not set in environment variables.")
        genai.configure(api_key=settings.GEMINI_API_KEY)
        _model = genai.GenerativeModel("gemini-2.0-flash-lite")
    return _model


SYSTEM_PROMPT = """You are a personal finance assistant. You help users understand their spending
patterns, identify areas to save money, and make smarter financial decisions.

You have access to the user's recent expense data. Be concise, actionable, and friendly.
Always reference specific numbers from their data when possible. Keep responses under 300 words.
Format with bullet points where helpful. If the user asks something unrelated to finance,
gently redirect them."""


async def get_ai_insight(question: str, expense_context: str, username: str) -> str:
    """Generate AI financial insight based on user question and expense data."""
    try:
        model = _get_model()
        prompt = f"""{SYSTEM_PROMPT}

User: {username}

=== EXPENSE DATA (most recent 50 expenses) ===
{expense_context}
=== END DATA ===

User's question: {question}

Please provide a helpful, data-driven response:"""

        response = model.generate_content(prompt)
        return response.text
    except ValueError as e:
        return f"⚠️ AI service not configured: {str(e)}"
    except Exception as e:
        return f"⚠️ Could not generate insight: {str(e)}"


async def get_spending_summary_insight(expense_context: str, username: str) -> str:
    """Auto-generate a monthly spending summary."""
    try:
        model = _get_model()
        prompt = f"""{SYSTEM_PROMPT}

User: {username}

=== EXPENSE DATA ===
{expense_context}
=== END DATA ===

Please provide a brief spending summary covering:
1. Total spending overview
2. Top 3 spending categories
3. One key saving suggestion
4. One positive observation

Keep it friendly and under 200 words."""

        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        return f"⚠️ Could not generate summary: {str(e)}"
