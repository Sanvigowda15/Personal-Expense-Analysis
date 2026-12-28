import pandas as pd
from pathlib import Path
from datetime import datetime

# Get the location of the CSV file
DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "expenses.csv"

# Create data folder if it doesn't exist
DATA_FILE.parent.mkdir(parents=True, exist_ok=True)

# Define columns
COLUMNS = [
    "expense_id",
    "date",
    "category",
    "description",
    "amount",
    "payment_method"
]


# Function to add a new expense
def add_expense():

    print("\n----- ADD NEW EXPENSE -----")

    try:
        date = input("Enter date (YYYY-MM-DD): ")

        # Validate date format
        datetime.strptime(date, "%Y-%m-%d")

        category = input("Enter category: ")
        description = input("Enter description: ")

        amount = float(input("Enter amount: "))

        if amount <= 0:
            print("Amount must be greater than zero.")
            return

        payment_method = input("Enter payment method: ")

        # Read existing expenses
        if DATA_FILE.exists():
            df = pd.read_csv(DATA_FILE)
        else:
            df = pd.DataFrame(columns=COLUMNS)

        # Generate expense ID
        if df.empty:
            expense_id = 1
        else:
            expense_id = int(df["expense_id"].max()) + 1

        # Create new expense
        new_expense = {
            "expense_id": expense_id,
            "date": date,
            "category": category,
            "description": description,
            "amount": amount,
            "payment_method": payment_method
        }

        # Add new expense to DataFrame
        df = pd.concat(
            [df, pd.DataFrame([new_expense])],
            ignore_index=True
        )

        # Save expenses
        df.to_csv(DATA_FILE, index=False)

        print("\nExpense added successfully!")

    except ValueError:
        print("Invalid input. Please enter a valid date and amount.")

    except PermissionError:
        print("Cannot access the CSV file. Close it if it is open elsewhere.")


# Function to view all expenses
def view_expenses():

    print("\n----- ALL EXPENSES -----")

    if not DATA_FILE.exists():
        print("No expenses found.")
        return

    df = pd.read_csv(DATA_FILE)

    if df.empty:
        print("No expenses recorded yet.")
        return

    print(df.to_string(index=False))


# Main menu
def main():

    while True:

        print("\n===== PERSONAL EXPENSE ANALYSIS SYSTEM =====")
        print("1. Add Expense")
        print("2. View All Expenses")
        print("3. Exit")

        choice = input("\nEnter your choice: ")

        if choice == "1":
            add_expense()

        elif choice == "2":
            view_expenses()

        elif choice == "3":
            print("Thank you for using the Expense Analysis System!")
            break

        else:
            print("Invalid choice. Please select 1, 2, or 3.")


# Run the application
if __name__ == "__main__":
    main()