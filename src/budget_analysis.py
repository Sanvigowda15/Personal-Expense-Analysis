import json
import pandas as pd
import streamlit as st
import matplotlib.pyplot as plt

from pathlib import Path
from datetime import datetime, date
import calendar


# File paths
BASE_DIR = Path(__file__).resolve().parent.parent

DATA_FILE = BASE_DIR / "data" / "expenses.csv"
BUDGET_FILE = BASE_DIR / "data" / "budgets.json"


# ---------------- BUDGET STORAGE ----------------

def load_budget():
    if not BUDGET_FILE.exists():
        return {}

    try:
        with open(BUDGET_FILE, "r") as file:
            return json.load(file)
    except (json.JSONDecodeError, OSError):
        return {}


def save_budget(data):
    BUDGET_FILE.parent.mkdir(parents=True, exist_ok=True)

    with open(BUDGET_FILE, "w") as file:
        json.dump(data, file, indent=4)


def get_current_budget():
    budgets = load_budget()
    month = datetime.now().strftime("%Y-%m")

    if month not in budgets:
        budgets[month] = {
            "monthly_budget": 0,
            "daily_budget": 0
        }

    if isinstance(budgets[month], (int, float)):
        budgets[month] = {
            "monthly_budget": budgets[month],
            "daily_budget": 0
        }

    return budgets, month, budgets[month]


# ---------------- EXPENSE DATA ----------------

def get_expenses():
    if not DATA_FILE.exists():
        return pd.DataFrame()

    df = pd.read_csv(DATA_FILE)

    if df.empty:
        return df

    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df["amount"] = pd.to_numeric(df["amount"], errors="coerce")

    return df.dropna(subset=["date", "amount"])


def get_budget_summary():
    df = get_expenses()

    budgets, month, current = get_current_budget()

    monthly_budget = float(current.get("monthly_budget", 0))
    daily_budget = float(current.get("daily_budget", 0))

    today = date.today()

    if df.empty:
        monthly_spending = 0
        today_spending = 0
    else:
        monthly_expenses = df[
            df["date"].dt.strftime("%Y-%m") == month
        ]

        today_expenses = df[
            df["date"].dt.date == today
        ]

        monthly_spending = monthly_expenses["amount"].sum()
        today_spending = today_expenses["amount"].sum()

    remaining_monthly = monthly_budget - monthly_spending

    days_remaining = (
        calendar.monthrange(today.year, today.month)[1] - today.day + 1
    )

    automatic_daily = max(0, remaining_monthly) / days_remaining

    recommended_daily = (
        daily_budget if daily_budget > 0 else automatic_daily
    )

    return {
        "monthly_budget": monthly_budget,
        "daily_budget": daily_budget,
        "recommended_daily": recommended_daily,
        "monthly_spending": monthly_spending,
        "today_spending": today_spending,
        "remaining_monthly": remaining_monthly,
        "remaining_daily": recommended_daily - today_spending,
        "days_remaining": days_remaining,
        "expenses": df
    }


# ---------------- DASHBOARD ----------------

def budget_dashboard():

    st.set_page_config(
        page_title="Budget Dashboard",
        page_icon="💰",
        layout="wide"
    )

    st.title("💰 Personal Budget Dashboard")

    st.caption(
        f"Date: {datetime.now().strftime('%d %B %Y')}"
    )

    summary = get_budget_summary()

    # Sidebar
    st.sidebar.title("Budget Settings")

    budgets, month, current = get_current_budget()

    with st.sidebar.form("budget_form"):

        st.subheader("Set Monthly Budget")

        monthly_budget = st.number_input(
            "Monthly Budget (₹)",
            min_value=0.0,
            value=float(current.get("monthly_budget", 0)),
            step=500.0
        )

        st.subheader("Set Daily Budget")

        daily_budget = st.number_input(
            "Daily Budget (₹)",
            min_value=0.0,
            value=float(current.get("daily_budget", 0)),
            step=100.0
        )

        submitted = st.form_submit_button("Save Budgets")

        if submitted:

            budgets[month] = {
                "monthly_budget": monthly_budget,
                "daily_budget": daily_budget
            }

            save_budget(budgets)

            st.sidebar.success("Budgets saved successfully!")

            st.rerun()

    st.sidebar.info(
        "Set daily budget to ₹0 to use the automatic daily recommendation."
    )

    # Budget cards
    st.subheader("Monthly Overview")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Monthly Budget",
        f"₹{summary['monthly_budget']:,.2f}"
    )

    col2.metric(
        "Monthly Spending",
        f"₹{summary['monthly_spending']:,.2f}"
    )

    col3.metric(
        "Remaining Budget",
        f"₹{summary['remaining_monthly']:,.2f}"
    )

    if summary["monthly_budget"] > 0:

        percentage = (
            summary["monthly_spending"] /
            summary["monthly_budget"]
        )

        st.write("### Monthly Budget Usage")

        st.progress(min(max(percentage, 0.0), 1.0))

        st.write(f"{percentage * 100:.2f}% used")

        if percentage > 1:
            st.error("You have exceeded your monthly budget!")

        elif percentage >= 0.8:
            st.warning("You have used 80% of your monthly budget!")

        else:
            st.success("You are within your monthly budget.")

    # Daily overview
    st.divider()

    st.subheader("Daily Overview")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Today's Spending",
        f"₹{summary['today_spending']:,.2f}"
    )

    col2.metric(
        "Recommended Daily Limit",
        f"₹{summary['recommended_daily']:,.2f}"
    )

    col3.metric(
        "Remaining Daily Limit",
        f"₹{summary['remaining_daily']:,.2f}"
    )

    if summary["remaining_daily"] < 0:
        st.error("You have exceeded today's recommended daily limit!")

    else:
        st.success("You are within today's recommended daily limit.")

    st.caption(
        "Daily limit is manually set if configured; otherwise, "
        "it is calculated from the remaining monthly budget."
    )

    # Expense chart
    st.divider()

    st.subheader("Daily Spending Trend")

    df = summary["expenses"]

    if not df.empty:

        current_month = datetime.now().strftime("%Y-%m")

        monthly_df = df[
            df["date"].dt.strftime("%Y-%m") == current_month
        ]

        if not monthly_df.empty:

            daily_totals = (
                monthly_df.groupby(monthly_df["date"].dt.day)["amount"]
                .sum()
            )

            fig, ax = plt.subplots(figsize=(10, 4))

            daily_totals.plot(
                kind="bar",
                ax=ax
            )

            ax.set_title("Daily Expenses This Month")
            ax.set_xlabel("Day of Month")
            ax.set_ylabel("Amount (₹)")

            st.pyplot(fig)

            plt.close(fig)

        else:
            st.info("No expenses recorded this month.")

    else:
        st.info("Add expenses to see your spending chart.")

    # Category analysis
    st.divider()

    st.subheader("Category-wise Spending")

    if not df.empty and "category" in df.columns:

        current_month = datetime.now().strftime("%Y-%m")

        monthly_df = df[
            df["date"].dt.strftime("%Y-%m") == current_month
        ]

        if not monthly_df.empty:

            category_totals = (
                monthly_df.groupby("category")["amount"].sum()
            )

            st.bar_chart(category_totals)

        else:
            st.info("No category expenses available.")

    # Recent expenses
    st.divider()

    st.subheader("Recent Expenses")

    if not df.empty:

        recent = df.sort_values(
            "date",
            ascending=False
        ).head(10)

        st.dataframe(
            recent,
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info("No expenses recorded yet.")


# ---------------- BUDGET MENU ----------------

def budget_menu():
    import subprocess
    import sys

    print("\n===== BUDGET MANAGEMENT =====")
    print("Opening Budget Dashboard...")

    subprocess.run([
        sys.executable,
        "-m",
        "streamlit",
        "run",
        str(Path(__file__).resolve())
    ])


if __name__ == "__main__":
    budget_dashboard()