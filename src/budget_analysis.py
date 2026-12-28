import pandas as pd
from pathlib import Path
from datetime import datetime, date

DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "expenses.csv"
BUDGET_FILE = Path(__file__).resolve().parent.parent / "data" / "budget.csv"


def save_budget(budget_type, amount):
    month = datetime.now().strftime("%Y-%m")

    if BUDGET_FILE.exists():
        budget_df = pd.read_csv(BUDGET_FILE)
    else:
        budget_df = pd.DataFrame(
            columns=["month", "daily_budget", "monthly_budget"]
        )

    # Support the old budget.csv format
    if "budget" in budget_df.columns:
        budget_df["monthly_budget"] = budget_df["budget"]
        budget_df.drop(columns=["budget"], inplace=True)

    for column in ["daily_budget", "monthly_budget"]:
        if column not in budget_df.columns:
            budget_df[column] = 0.0

    current_month = budget_df["month"] == month

    if current_month.any():
        budget_df.loc[current_month, budget_type] = amount
    else:
        new_row = {
            "month": month,
            "daily_budget": 0.0,
            "monthly_budget": 0.0
        }
        new_row[budget_type] = amount

        budget_df = pd.concat(
            [budget_df, pd.DataFrame([new_row])],
            ignore_index=True
        )

    budget_df.to_csv(BUDGET_FILE, index=False)


def set_daily_budget():
    print("\n----- SET DAILY BUDGET -----")

    try:
        amount = float(input("Enter your daily budget: Rs. "))

        if amount <= 0:
            print("Budget must be greater than zero.")
            return

        save_budget("daily_budget", amount)

        print(f"Daily budget set to Rs. {amount:.2f}")

    except ValueError:
        print("Please enter a valid amount.")


def set_monthly_budget():
    print("\n----- SET MONTHLY BUDGET -----")

    try:
        amount = float(input("Enter your monthly budget: Rs. "))

        if amount <= 0:
            print("Budget must be greater than zero.")
            return

        save_budget("monthly_budget", amount)

        print(f"Monthly budget set to Rs. {amount:.2f}")

    except ValueError:
        print("Please enter a valid amount.")


def get_current_budgets():
    month = datetime.now().strftime("%Y-%m")

    if not BUDGET_FILE.exists():
        return None

    budget_df = pd.read_csv(BUDGET_FILE)

    if "budget" in budget_df.columns:
        budget_df["monthly_budget"] = budget_df["budget"]

    current = budget_df[budget_df["month"] == month]

    if current.empty:
        return None

    row = current.iloc[0]

    daily_budget = float(row.get("daily_budget", 0) or 0)
    monthly_budget = float(row.get("monthly_budget", 0) or 0)

    return daily_budget, monthly_budget


def get_expenses():
    if not DATA_FILE.exists():
        return pd.DataFrame()

    df = pd.read_csv(DATA_FILE)

    if df.empty:
        return df

    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df["amount"] = pd.to_numeric(df["amount"], errors="coerce")
    df = df.dropna(subset=["date", "amount"])

    return df


def daily_budget_analysis():
    print("\n----- DAILY BUDGET ANALYSIS -----")

    budgets = get_current_budgets()

    if budgets is None or budgets[0] <= 0:
        print("Please set your daily budget first.")
        return

    daily_budget = budgets[0]
    df = get_expenses()

    today = date.today()

    if df.empty:
        today_spending = 0
    else:
        today_expenses = df[df["date"].dt.date == today]
        today_spending = today_expenses["amount"].sum()

    remaining = daily_budget - today_spending
    percentage = (today_spending / daily_budget) * 100

    print(f"\nDate: {today}")
    print(f"Daily Budget: Rs. {daily_budget:.2f}")
    print(f"Today's Spending: Rs. {today_spending:.2f}")
    print(f"Remaining Budget: Rs. {remaining:.2f}")
    print(f"Budget Used: {percentage:.2f}%")

    if remaining < 0:
        print("\nWARNING: You have exceeded your daily budget!")
    elif percentage >= 80:
        print("\nWARNING: You have used 80% or more of your daily budget!")
    else:
        print("\nYou are within your daily budget. Keep it up!")


def monthly_budget_analysis():
    print("\n----- MONTHLY BUDGET ANALYSIS -----")

    budgets = get_current_budgets()

    if budgets is None or budgets[1] <= 0:
        print("Please set your monthly budget first.")
        return

    monthly_budget = budgets[1]
    df = get_expenses()

    current_month = datetime.now().strftime("%Y-%m")

    if df.empty:
        monthly_spending = 0
    else:
        month_expenses = df[
            df["date"].dt.strftime("%Y-%m") == current_month
        ]
        monthly_spending = month_expenses["amount"].sum()

    remaining = monthly_budget - monthly_spending
    percentage = (monthly_spending / monthly_budget) * 100

    print(f"\nMonth: {current_month}")
    print(f"Monthly Budget: Rs. {monthly_budget:.2f}")
    print(f"Total Spending: Rs. {monthly_spending:.2f}")
    print(f"Remaining Budget: Rs. {remaining:.2f}")
    print(f"Budget Used: {percentage:.2f}%")

    if remaining < 0:
        print("\nWARNING: You have exceeded your monthly budget!")
    elif percentage >= 80:
        print("\nWARNING: You have used 80% or more of your monthly budget!")
    else:
        print("\nYou are within your monthly budget. Keep it up!")


def budget_menu():
    while True:
        print("\n===== BUDGET MANAGEMENT =====")
        print("1. Set Daily Budget")
        print("2. Set Monthly Budget")
        print("3. View Daily Budget Analysis")
        print("4. View Monthly Budget Analysis")
        print("5. Back to Main Menu")

        choice = input("\nEnter your choice: ")

        if choice == "1":
            set_daily_budget()

        elif choice == "2":
            set_monthly_budget()

        elif choice == "3":
            daily_budget_analysis()

        elif choice == "4":
            monthly_budget_analysis()

        elif choice == "5":
            break

        else:
            print("Invalid choice. Please try again.")


if __name__ == "__main__":
    budget_menu()