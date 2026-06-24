"""
Personal Expense Tracker — Streamlit Frontend
"""
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, date
import api_client as api

# ─── Page Config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Expense Tracker AI",
    page_icon="💸",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── Custom CSS ───────────────────────────────────────────────────────────────
st.markdown("""
<style>
    .main { background-color: #0f1117; }
    .metric-card {
        background: linear-gradient(135deg, #1e2130, #262b3d);
        border: 1px solid #2d3250;
        border-radius: 12px;
        padding: 20px;
        text-align: center;
        margin: 4px;
    }
    .metric-value { font-size: 28px; font-weight: 700; color: #7c83fd; }
    .metric-label { font-size: 13px; color: #8b92a5; margin-top: 4px; }
    .chat-user {
        background: #1e3a5f;
        border-radius: 12px 12px 2px 12px;
        padding: 10px 16px;
        margin: 6px 0 6px 40px;
        color: #e2e8f0;
        font-size: 14px;
    }
    .chat-ai {
        background: #1a2535;
        border: 1px solid #2d3250;
        border-radius: 12px 12px 12px 2px;
        padding: 10px 16px;
        margin: 6px 40px 6px 0;
        color: #e2e8f0;
        font-size: 14px;
    }
    .stButton > button {
        border-radius: 8px;
        font-weight: 600;
    }
    .category-badge {
        display: inline-block;
        padding: 2px 10px;
        border-radius: 20px;
        font-size: 12px;
        font-weight: 600;
    }
</style>
""", unsafe_allow_html=True)

CATEGORIES = [
    "Food & Dining", "Transport", "Shopping", "Utilities", "Health & Medical",
    "Entertainment", "Travel", "Education", "Housing & Rent", "Personal Care",
    "Investment", "Other",
]

PAYMENT_METHODS = ["Cash", "Credit Card", "Debit Card", "UPI", "Bank Transfer", "Other"]

CATEGORY_COLORS = {
    "Food & Dining": "#FF6B6B", "Transport": "#4ECDC4", "Shopping": "#45B7D1",
    "Utilities": "#96CEB4", "Health & Medical": "#FFEAA7", "Entertainment": "#DDA0DD",
    "Travel": "#98D8C8", "Education": "#F0E68C", "Housing & Rent": "#FFB347",
    "Personal Care": "#87CEEB", "Investment": "#90EE90", "Other": "#D3D3D3",
}

# ─── Session State Init ───────────────────────────────────────────────────────
for key, default in [
    ("token", None), ("user", None), ("chat_history", []), ("page", "dashboard")
]:
    if key not in st.session_state:
        st.session_state[key] = default


# ─── Auth Pages ───────────────────────────────────────────────────────────────

def auth_page():
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.markdown("<h1 style='text-align:center;font-size:42px;'>💸 ExpenseAI</h1>", unsafe_allow_html=True)
        st.markdown("<p style='text-align:center;color:#8b92a5;'>Your AI-powered personal finance companion</p>", unsafe_allow_html=True)
        st.markdown("<br>", unsafe_allow_html=True)

        tab1, tab2 = st.tabs(["🔑 Login", "📝 Register"])

        with tab1:
            with st.form("login_form"):
                username = st.text_input("Username")
                password = st.text_input("Password", type="password")
                submitted = st.form_submit_button("Login", use_container_width=True, type="primary")
                if submitted:
                    if not username or not password:
                        st.error("Please fill in all fields.")
                    else:
                        result = api.login(username, password)
                        if result:
                            st.session_state.token = result["access_token"]
                            st.session_state.user = result["user"]
                            st.rerun()

        with tab2:
            with st.form("register_form"):
                full_name = st.text_input("Full Name")
                email = st.text_input("Email")
                username = st.text_input("Username")
                password = st.text_input("Password", type="password")
                confirm = st.text_input("Confirm Password", type="password")
                submitted = st.form_submit_button("Create Account", use_container_width=True, type="primary")
                if submitted:
                    if password != confirm:
                        st.error("Passwords do not match.")
                    elif not all([full_name, email, username, password]):
                        st.error("Please fill in all fields.")
                    else:
                        result = api.register(email, username, password, full_name)
                        if result:
                            st.session_state.token = result["access_token"]
                            st.session_state.user = result["user"]
                            st.success("Account created! Welcome!")
                            st.rerun()


# ─── Sidebar ─────────────────────────────────────────────────────────────────

def render_sidebar():
    with st.sidebar:
        user = st.session_state.user
        st.markdown(f"### 👤 {user['full_name'] or user['username']}")
        st.markdown(f"<small style='color:#8b92a5'>{user['email']}</small>", unsafe_allow_html=True)
        st.divider()

        pages = {
            "📊 Dashboard": "dashboard",
            "💰 Expenses": "expenses",
            "➕ Add Expense": "add_expense",
            "📈 Analytics": "analytics",
            "🎯 Budgets": "budgets",
            "🤖 AI Assistant": "ai_chat",
        }
        for label, page in pages.items():
            if st.button(label, use_container_width=True,
                         type="primary" if st.session_state.page == page else "secondary"):
                st.session_state.page = page
                st.rerun()

        st.divider()
        if st.button("🚪 Logout", use_container_width=True):
            for key in ["token", "user", "chat_history", "page"]:
                st.session_state[key] = None if key != "chat_history" else []
            st.session_state.page = "dashboard"
            st.rerun()


# ─── Dashboard ────────────────────────────────────────────────────────────────

def dashboard_page():
    st.title("📊 Dashboard")
    now = datetime.now()

    # Summary metrics
    summary = api.get_expense_summary(year=now.year, month=now.month)
    all_summary = api.get_expense_summary()

    col1, col2, col3, col4 = st.columns(4)
    metrics = [
        (col1, f"${summary['total']:,.2f}", "This Month's Spending"),
        (col2, str(summary['count']), "Transactions This Month"),
        (col3, f"${all_summary['total']:,.2f}", "All-Time Total"),
        (col4, str(all_summary['count']), "Total Transactions"),
    ]
    for col, val, label in metrics:
        with col:
            st.markdown(
                f'<div class="metric-card"><div class="metric-value">{val}</div>'
                f'<div class="metric-label">{label}</div></div>',
                unsafe_allow_html=True,
            )

    st.markdown("<br>", unsafe_allow_html=True)

    col_left, col_right = st.columns([1.2, 1])

    with col_left:
        st.subheader("📅 Monthly Spending Trend")
        monthly_data = all_summary.get("by_month", {})
        if monthly_data:
            df_month = pd.DataFrame(
                list(monthly_data.items()), columns=["Month", "Amount"]
            ).sort_values("Month")
            fig = px.area(
                df_month, x="Month", y="Amount",
                color_discrete_sequence=["#7c83fd"],
                template="plotly_dark",
            )
            fig.update_layout(
                paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                margin=dict(l=0, r=0, t=10, b=0), height=280,
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No spending data yet. Add your first expense!")

    with col_right:
        st.subheader("🍩 Category Breakdown")
        cat_data = summary.get("by_category", {})
        if cat_data:
            fig = px.pie(
                values=list(cat_data.values()),
                names=list(cat_data.keys()),
                color=list(cat_data.keys()),
                color_discrete_map=CATEGORY_COLORS,
                template="plotly_dark",
                hole=0.45,
            )
            fig.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                margin=dict(l=0, r=0, t=10, b=0),
                height=280,
                legend=dict(font=dict(size=11)),
                showlegend=True,
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No category data yet.")

    # Recent expenses
    st.subheader("🕒 Recent Transactions")
    recent = api.list_expenses({"limit": 8})
    if recent:
        for e in recent:
            col_a, col_b, col_c, col_d = st.columns([3, 1.5, 1.5, 1])
            with col_a:
                st.markdown(f"**{e['title']}**")
                dt = datetime.fromisoformat(e['date'].replace('Z', '+00:00'))
                st.caption(f"{dt.strftime('%b %d, %Y')} · {e.get('payment_method', 'Cash')}")
            with col_b:
                color = CATEGORY_COLORS.get(e['category'], '#D3D3D3')
                st.markdown(
                    f'<span style="background:{color}22;color:{color};padding:3px 10px;border-radius:20px;font-size:12px">{e["category"]}</span>',
                    unsafe_allow_html=True,
                )
            with col_c:
                st.markdown(f"<h4 style='color:#7c83fd;margin:0'>${e['amount']:,.2f}</h4>", unsafe_allow_html=True)
            with col_d:
                if st.button("🗑️", key=f"del_dash_{e['id']}"):
                    if api.delete_expense(e['id']):
                        st.success("Deleted!")
                        st.rerun()
            st.divider()
    else:
        st.info("No expenses yet. Add your first expense!")

    # AI quick summary
    st.subheader("🤖 AI Quick Summary")
    if st.button("✨ Generate AI Spending Summary", type="primary"):
        with st.spinner("Analysing your finances..."):
            summary_text = api.get_ai_summary()
            st.markdown(summary_text)


# ─── Expenses List ────────────────────────────────────────────────────────────

def expenses_page():
    st.title("💰 My Expenses")

    with st.expander("🔍 Filters", expanded=False):
        col1, col2, col3 = st.columns(3)
        with col1:
            start = st.date_input("From", value=None)
            end = st.date_input("To", value=None)
        with col2:
            cat_filter = st.selectbox("Category", ["All"] + CATEGORIES)
            pay_filter = st.selectbox("Payment Method", ["All"] + PAYMENT_METHODS)
        with col3:
            min_amt = st.number_input("Min Amount", min_value=0.0, value=0.0)
            max_amt = st.number_input("Max Amount", min_value=0.0, value=0.0)

    params = {"limit": 200}
    if start:
        params["start_date"] = datetime.combine(start, datetime.min.time()).isoformat()
    if end:
        params["end_date"] = datetime.combine(end, datetime.max.time()).isoformat()
    if cat_filter != "All":
        params["category"] = cat_filter
    if pay_filter != "All":
        params["payment_method"] = pay_filter
    if min_amt > 0:
        params["min_amount"] = min_amt
    if max_amt > 0:
        params["max_amount"] = max_amt

    expenses = api.list_expenses(params)
    st.markdown(f"**{len(expenses)} expenses found**")

    if not expenses:
        st.info("No expenses match your filters.")
        return

    for e in expenses:
        with st.container():
            col_a, col_b, col_c, col_d, col_e = st.columns([3, 2, 1.5, 1, 1])
            with col_a:
                st.markdown(f"**{e['title']}**")
                desc = e.get('description', '')
                if desc:
                    st.caption(desc[:60] + ("..." if len(desc) > 60 else ""))
                dt = datetime.fromisoformat(e['date'].replace('Z', '+00:00'))
                st.caption(f"📅 {dt.strftime('%b %d, %Y')}  💳 {e.get('payment_method', 'Cash')}")
            with col_b:
                color = CATEGORY_COLORS.get(e['category'], '#D3D3D3')
                st.markdown(
                    f'<span style="background:{color}22;color:{color};padding:3px 10px;border-radius:20px;font-size:12px">{e["category"]}</span>',
                    unsafe_allow_html=True,
                )
                if e.get('tags'):
                    st.caption(f"🏷️ {e['tags']}")
            with col_c:
                st.markdown(f"<h4 style='color:#7c83fd;margin:4px 0'>${e['amount']:,.2f}</h4>", unsafe_allow_html=True)
            with col_d:
                if st.button("✏️", key=f"edit_{e['id']}", help="Edit"):
                    st.session_state[f"editing_{e['id']}"] = True
                    st.rerun()
            with col_e:
                if st.button("🗑️", key=f"del_{e['id']}", help="Delete"):
                    if api.delete_expense(e['id']):
                        st.success("Deleted!")
                        st.rerun()

            # Inline edit form
            if st.session_state.get(f"editing_{e['id']}"):
                with st.form(f"edit_form_{e['id']}"):
                    st.markdown("**Edit Expense**")
                    c1, c2 = st.columns(2)
                    with c1:
                        new_title = st.text_input("Title", value=e['title'])
                        new_amt = st.number_input("Amount", value=e['amount'], min_value=0.01)
                        new_cat = st.selectbox("Category", CATEGORIES,
                                               index=CATEGORIES.index(e['category']) if e['category'] in CATEGORIES else 0)
                    with c2:
                        new_desc = st.text_input("Description", value=e.get('description', '') or "")
                        new_pay = st.selectbox("Payment", PAYMENT_METHODS,
                                               index=PAYMENT_METHODS.index(e['payment_method']) if e.get('payment_method') in PAYMENT_METHODS else 0)
                        new_tags = st.text_input("Tags", value=e.get('tags', '') or "")
                    col_save, col_cancel = st.columns(2)
                    with col_save:
                        if st.form_submit_button("💾 Save", type="primary", use_container_width=True):
                            result = api.update_expense(e['id'], {
                                "title": new_title, "amount": new_amt, "category": new_cat,
                                "description": new_desc, "payment_method": new_pay, "tags": new_tags,
                            })
                            if result:
                                st.session_state.pop(f"editing_{e['id']}", None)
                                st.success("Updated!")
                                st.rerun()
                    with col_cancel:
                        if st.form_submit_button("Cancel", use_container_width=True):
                            st.session_state.pop(f"editing_{e['id']}", None)
                            st.rerun()

            st.divider()


# ─── Add Expense ──────────────────────────────────────────────────────────────

def add_expense_page():
    st.title("➕ Add New Expense")

    with st.form("add_expense_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            title = st.text_input("Expense Title *", placeholder="e.g. Lunch at restaurant")
            amount = st.number_input("Amount ($) *", min_value=0.01, step=0.01)
            category = st.selectbox("Category", ["Auto-detect"] + CATEGORIES)
            expense_date = st.date_input("Date *", value=date.today())
        with col2:
            description = st.text_area("Description", placeholder="Optional notes...")
            payment_method = st.selectbox("Payment Method", PAYMENT_METHODS)
            tags = st.text_input("Tags", placeholder="e.g. work, travel, team (comma-separated)")

        submitted = st.form_submit_button("💾 Save Expense", type="primary", use_container_width=True)
        if submitted:
            if not title:
                st.error("Title is required.")
            else:
                data = {
                    "title": title,
                    "amount": amount,
                    "category": None if category == "Auto-detect" else category,
                    "date": datetime.combine(expense_date, datetime.min.time()).isoformat(),
                    "description": description or None,
                    "payment_method": payment_method,
                    "tags": tags or None,
                }
                result = api.create_expense(data)
                if result:
                    st.success(f"✅ Expense '{title}' saved! Category: **{result['category']}**")

    # Quick add recent suggestions
    st.divider()
    st.subheader("💡 Quick Tips")
    col1, col2, col3 = st.columns(3)
    with col1:
        st.info("🤖 **Auto-categorization**: Leave category as 'Auto-detect' and the system will classify your expense intelligently.")
    with col2:
        st.info("🏷️ **Tags**: Use tags like 'work', 'personal', 'urgent' to organize expenses beyond categories.")
    with col3:
        st.info("📅 **Date**: You can backdate expenses to record past transactions accurately.")


# ─── Analytics ────────────────────────────────────────────────────────────────

def analytics_page():
    st.title("📈 Analytics")

    now = datetime.now()
    col1, col2, col3 = st.columns(3)
    with col1:
        year = st.selectbox("Year", list(range(now.year, 2019, -1)), index=0)
    with col2:
        month_names = ["All Year", "Jan", "Feb", "Mar", "Apr", "May", "Jun",
                       "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
        month_sel = st.selectbox("Month", month_names)
        month = month_names.index(month_sel) if month_sel != "All Year" else None
    with col3:
        st.markdown("<br>", unsafe_allow_html=True)
        refresh = st.button("🔄 Refresh", use_container_width=True)

    summary = api.get_expense_summary(year=year, month=month)

    # Totals row
    col1, col2, col3 = st.columns(3)
    col1.metric("Total Spent", f"${summary['total']:,.2f}")
    col2.metric("Transactions", summary['count'])
    avg = summary['total'] / summary['count'] if summary['count'] else 0
    col3.metric("Avg per Transaction", f"${avg:,.2f}")

    st.markdown("<br>", unsafe_allow_html=True)

    # Category bar chart
    cat_data = summary.get("by_category", {})
    if cat_data:
        col_left, col_right = st.columns(2)
        with col_left:
            st.subheader("📊 Spending by Category")
            df_cat = pd.DataFrame(list(cat_data.items()), columns=["Category", "Amount"])
            df_cat = df_cat.sort_values("Amount", ascending=True)
            colors = [CATEGORY_COLORS.get(c, "#7c83fd") for c in df_cat["Category"]]
            fig = go.Figure(go.Bar(
                x=df_cat["Amount"], y=df_cat["Category"],
                orientation="h",
                marker_color=colors,
                text=[f"${v:,.2f}" for v in df_cat["Amount"]],
                textposition="outside",
            ))
            fig.update_layout(
                template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)", margin=dict(l=0, r=80, t=10, b=0),
                height=350, xaxis_title="Amount ($)",
            )
            st.plotly_chart(fig, use_container_width=True)

        with col_right:
            st.subheader("🍩 Distribution")
            fig2 = px.pie(
                values=list(cat_data.values()), names=list(cat_data.keys()),
                color=list(cat_data.keys()), color_discrete_map=CATEGORY_COLORS,
                template="plotly_dark", hole=0.4,
            )
            fig2.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                margin=dict(l=0, r=0, t=10, b=0), height=350,
            )
            st.plotly_chart(fig2, use_container_width=True)

        # Category table
        st.subheader("📋 Category Breakdown")
        total = summary['total'] or 1
        rows = [{"Category": k, "Amount": f"${v:,.2f}", "% of Total": f"{v/total*100:.1f}%"}
                for k, v in cat_data.items()]
        st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)

    # Monthly trend
    monthly_data = summary.get("by_month", {})
    if monthly_data and len(monthly_data) > 1:
        st.subheader("📅 Monthly Trend")
        df_month = pd.DataFrame(list(monthly_data.items()), columns=["Month", "Amount"])
        fig3 = px.line(
            df_month, x="Month", y="Amount",
            markers=True, template="plotly_dark",
            color_discrete_sequence=["#7c83fd"],
        )
        fig3.update_layout(
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            margin=dict(l=0, r=0, t=10, b=0), height=280,
        )
        fig3.update_traces(line_width=3, marker_size=8)
        st.plotly_chart(fig3, use_container_width=True)

    if not cat_data:
        st.info("No expense data for the selected period.")


# ─── Budgets ─────────────────────────────────────────────────────────────────

def budgets_page():
    st.title("🎯 Budget Tracker")
    now = datetime.now()

    col1, col2 = st.columns([1, 2])
    with col1:
        bm = st.selectbox("Month", range(1, 13), index=now.month - 1,
                          format_func=lambda x: datetime(2000, x, 1).strftime("%B"))
        by = st.number_input("Year", min_value=2020, max_value=2030, value=now.year)

    with col2:
        st.subheader("Set a Budget")
        with st.form("budget_form", clear_on_submit=True):
            bc1, bc2, bc3 = st.columns(3)
            with bc1:
                bcat = st.selectbox("Category", CATEGORIES)
            with bc2:
                blimit = st.number_input("Monthly Limit ($)", min_value=1.0)
            with bc3:
                st.markdown("<br>", unsafe_allow_html=True)
                if st.form_submit_button("Set Budget", type="primary", use_container_width=True):
                    result = api.create_budget({
                        "category": bcat, "monthly_limit": blimit,
                        "month": bm, "year": by,
                    })
                    if result:
                        st.success(f"Budget set: {bcat} → ${blimit:,.2f}")
                        st.rerun()

    st.divider()
    st.subheader(f"Budget Status — {datetime(2000, bm, 1).strftime('%B')} {by}")
    statuses = api.get_budget_status(bm, by)

    if not statuses:
        st.info("No budgets set for this month. Set one above!")
        return

    for s in statuses:
        b = s["budget"]
        pct = min(s["percentage_used"], 100)
        color = "#ef4444" if pct >= 90 else "#f59e0b" if pct >= 70 else "#10b981"
        status_icon = "🔴" if pct >= 90 else "🟡" if pct >= 70 else "🟢"

        col_a, col_b, col_c = st.columns([2, 1, 1])
        with col_a:
            st.markdown(f"**{status_icon} {b['category']}**")
            st.progress(pct / 100)
        with col_b:
            st.metric("Spent", f"${s['spent']:,.2f}", delta=f"${s['remaining']:,.2f} left",
                      delta_color="normal" if s['remaining'] >= 0 else "inverse")
        with col_c:
            st.metric("Budget", f"${b['monthly_limit']:,.2f}", delta=f"{pct:.0f}% used",
                      delta_color="off")
        st.markdown("")


# ─── AI Chat ─────────────────────────────────────────────────────────────────

def ai_chat_page():
    st.title("🤖 AI Financial Assistant")
    st.caption("Ask me anything about your spending patterns, saving tips, or financial insights.")

    # Suggested questions
    suggestions = [
        "Where did I spend the most this month?",
        "Summarize my expenses and suggest savings",
        "Which category should I cut back on?",
        "How does my spending compare month over month?",
        "What are my top 3 unnecessary expenses?",
    ]
    st.markdown("**💡 Try asking:**")
    cols = st.columns(len(suggestions))
    for i, (col, q) in enumerate(zip(cols, suggestions)):
        with col:
            if st.button(q, key=f"sugg_{i}", use_container_width=True):
                st.session_state.chat_history.append({"role": "user", "content": q})
                with st.spinner("Thinking..."):
                    answer = api.ask_ai(q)
                st.session_state.chat_history.append({"role": "ai", "content": answer})
                st.rerun()

    st.divider()

    # Chat history
    chat_container = st.container()
    with chat_container:
        for msg in st.session_state.chat_history:
            if msg["role"] == "user":
                st.markdown(
                    f'<div class="chat-user">👤 <strong>You:</strong> {msg["content"]}</div>',
                    unsafe_allow_html=True,
                )
            else:
                st.markdown(
                    f'<div class="chat-ai">🤖 <strong>AI:</strong><br>{msg["content"]}</div>',
                    unsafe_allow_html=True,
                )

    st.markdown("<br>", unsafe_allow_html=True)

    # Input
    col_input, col_btn = st.columns([5, 1])
    with col_input:
        user_input = st.text_input(
            "Ask your financial question...",
            key="chat_input",
            label_visibility="collapsed",
            placeholder="e.g. How much did I spend on food last month?",
        )
    with col_btn:
        send = st.button("Send ➤", type="primary", use_container_width=True)

    if send and user_input.strip():
        st.session_state.chat_history.append({"role": "user", "content": user_input})
        with st.spinner("Analysing your finances..."):
            answer = api.ask_ai(user_input)
        st.session_state.chat_history.append({"role": "ai", "content": answer})
        st.rerun()

    if st.session_state.chat_history:
        if st.button("🗑️ Clear Chat"):
            st.session_state.chat_history = []
            st.rerun()


# ─── Router ───────────────────────────────────────────────────────────────────

def main():
    if not st.session_state.token:
        auth_page()
        return

    render_sidebar()
    page = st.session_state.page

    if page == "dashboard":
        dashboard_page()
    elif page == "expenses":
        expenses_page()
    elif page == "add_expense":
        add_expense_page()
    elif page == "analytics":
        analytics_page()
    elif page == "budgets":
        budgets_page()
    elif page == "ai_chat":
        ai_chat_page()


if __name__ == "__main__":
    main()
