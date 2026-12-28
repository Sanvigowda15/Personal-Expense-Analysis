import pandas as pd
from pathlib import Path
from datetime import datetime
from expense_analysis import expense_analysis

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


# Function to update an existing expense
def update_expense():

    print("\n----- UPDATE EXPENSE -----")

    if not DATA_FILE.exists():
        print("No expenses found.")
        return

    df = pd.read_csv(DATA_FILE)

    if df.empty:
        print("No expenses available to update.")
        return

    # Display existing expenses
    print(df.to_string(index=False))

    try:
        # Ask for expense ID
        expense_id = int(input("\nEnter Expense ID to update: "))

        # Check whether ID exists
        if expense_id not in df["expense_id"].values:
            print("Expense ID not found.")
            return

        # Find the matching expense
        index = df.index[df["expense_id"] == expense_id][0]

        print("\nEnter new details:")

        date = input("Enter new date (YYYY-MM-DD): ")

        # Validate date format
        datetime.strptime(date, "%Y-%m-%d")

        category = input("Enter new category: ")
        description = input("Enter new description: ")

        amount = float(input("Enter new amount: "))

        if amount <= 0:
            print("Amount must be greater than zero.")
            return

        payment_method = input("Enter new payment method: ")

        # Update the selected row
        df.loc[index, "date"] = date
        df.loc[index, "category"] = category
        df.loc[index, "description"] = description
        df.loc[index, "amount"] = amount
        df.loc[index, "payment_method"] = payment_method

        # Save updated data
        df.to_csv(DATA_FILE, index=False)

        print("\nExpense updated successfully!")

    except ValueError:
        print("Invalid input. Please enter a valid ID, date, and amount.")

    except PermissionError:
        print("Cannot access the CSV file. Close it if it is open elsewhere.")


# Function to delete an existing expense
def delete_expense():

    print("\n----- DELETE EXPENSE -----")

    if not DATA_FILE.exists():
        print("No expenses found.")
        return

    df = pd.read_csv(DATA_FILE)

    if df.empty:
        print("No expenses available to delete.")
        return

    # Display existing expenses
    print(df.to_string(index=False))

    try:
        # Ask for expense ID
        expense_id = int(input("\nEnter Expense ID to delete: "))

        # Check whether ID exists
        if expense_id not in df["expense_id"].values:
            print("Expense ID not found.")
            return

        # Delete the selected expense
        df = df[df["expense_id"] != expense_id]

        # Save remaining expenses
        df.to_csv(DATA_FILE, index=False)

        print("\nExpense deleted successfully!")

    except ValueError:
        print("Invalid input. Please enter a valid Expense ID.")

    except PermissionError:
        print("Cannot access the CSV file. Close it if it is open elsewhere.")


# Function to search expenses
def search_expense():

    print("\n----- SEARCH EXPENSE -----")

    if not DATA_FILE.exists():
        print("No expenses found.")
        return

    df = pd.read_csv(DATA_FILE)

    if df.empty:
        print("No expenses recorded yet.")
        return

    print("\n1. Search by Expense ID")
    print("2. Search by Category")
    print("3. Search by Date")

    choice = input("\nEnter your choice: ")

    if choice == "1":

        try:
            expense_id = int(input("Enter Expense ID: "))

            result = df[df["expense_id"] == expense_id]

        except ValueError:
            print("Please enter a valid Expense ID.")
            return

    elif choice == "2":

        category = input("Enter Category: ")

        result = df[
            df["category"].str.contains(
                category,
                case=False,
                na=False
            )
        ]

    elif choice == "3":

        date = input("Enter Date (YYYY-MM-DD): ")

        try:
            datetime.strptime(date, "%Y-%m-%d")
        except ValueError:
            print("Invalid date format.")
            return

        result = df[df["date"] == date]

    else:
        print("Invalid choice.")
        return

    if result.empty:
        print("\nNo matching expenses found.")
    else:
        print("\n----- SEARCH RESULTS -----")
        print(result.to_string(index=False))


# Main menu

# Main menu
def main():

    while True:

        print("\n===== PERSONAL EXPENSE ANALYSIS SYSTEM =====")
        print("1. Add Expense")
        print("2. View All Expenses")
        print("3. Update Expense")
        print("4. Delete Expense")
        print("5. Search Expense")
        print("6. Expense Analysis")
        print("7. Exit")

        choice = input("\nEnter your choice: ")

        if choice == "1":
            add_expense()

        elif choice == "2":
            view_expenses()

        elif choice == "3":
            update_expense()

        elif choice == "4":
            delete_expense()

        elif choice == "5":
            search_expense()

        elif choice == "6":
            expense_analysis()

        elif choice == "7":
            print("Thank you for using the Expense Analysis System!")
            break

        else:
            print("Invalid choice. Please select 1, 2, 3, 4, 5, 6, or 7.")


# Run the application
if __name__ == "__main__":
    main()
