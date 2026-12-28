import pandas as pd
from pathlib import Path
from datetime import datetime

# Location of the expense CSV file
DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "expenses.csv"

# Columns of our expense dataset
COLUMNS = [
    "expense_id",
    "date",
    "category",
    "description",
    "amount",
    "payment_method"
]


def add_expense():

    print("\n----- ADD NEW EXPENSE -----")

    date = input("Enter date (YYYY-MM-DD): ")

    category = input("Enter category: ")

    description = input("Enter description: ")

    amount = float(input("Enter amount: "))

    payment_method = input("Enter payment method: ")

    # Validate date
    datetime.strptime(date, "%Y-%m-%d")

    # Validate amount
    if amount <= 0:
        print("Amount must be greater than zero.")
        return

    # Check whether CSV file already exists
    if DATA_FILE.exists():
        df = pd.read_csv(DATA_FILE)
    else:
        df = pd.DataFrame(columns=COLUMNS)

    # Generate a new expense ID
    if df.empty:
        expense_id = 1
    else:
        expense_id = int(df["expense_id"].max()) + 1

    # Create a new expense record
    new_expense = {
        "expense_id": expense_id,
        "date": date,
        "category": category,
        "description": description,
        "amount": amount,
        "payment_method": payment_method
    }

    # Add the new record to the DataFrame
    df = pd.concat(
        [df, pd.DataFrame([new_expense])],
        ignore_index=True
    )

    # Save the DataFrame into CSV
    df.to_csv(DATA_FILE, index=False)

    print("\nExpense added successfully!")
    
if __name__ == "__main__":
 add_expense()