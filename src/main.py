from expense_manager import (
    add_expense,
    view_expenses,
    update_expense,
    delete_expense,
    search_expense
)

from expense_analysis import expense_analysis
from budget_analysis import budget_menu


def main():

    while True:

        print("\n========== PERSONAL EXPENSE TRACKER ==========")

        print("1. Add Expense")
        print("2. View Expenses")
        print("3. Update Expense")
        print("4. Delete Expense")
        print("5. Search Expense")
        print("6. Expense Analysis")
        print("7. Budget Management")
        print("8. Exit")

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
            budget_menu()

        elif choice == "8":
            print("Thank you for using Personal Expense Tracker!")
            break

        else:
            print("Invalid choice. Please try again.")


if __name__ == "__main__":
    main()