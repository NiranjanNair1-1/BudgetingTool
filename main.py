import data_manager
import expenses
import reports


# Show saved months, then ask which month to open or create.
def choose_file():
    print("\nSAVED MONTHS")
    months = data_manager.saved_months()
    for month in months:
        label = data_manager.month_name(month)
        print(label)
    month = data_manager.choose_month()
    return month


# Set or change one category's CHF budget for the selected month.
def set_category_budget(data, month):
    category = data_manager.choose_category()
    amount = data_manager.read_money("Monthly budget (CHF, 0 = no spending): ")
    plan = data["plans"][month]
    budgets = plan["category_budgets"]
    budgets[category] = amount
    money = data_manager.francs(amount)
    print(f"{category} budget saved: {money}")


# Set a personal goal for this month; zero turns the target off.
def set_savings_goal(data, month):
    plan = data["plans"][month]
    name = input("Goal name, e.g. Laptop (Enter keeps the current name): ")
    name = name.strip()
    if name == "":
        name = plan["savings_name"]
    goal = data_manager.read_money("Monthly savings target amount (CHF, 0 = no target): ")
    plan["savings_name"] = name
    plan["savings_goal"] = goal
    print("Savings goal saved for this month.")


# Record the total actually set aside, rather than assuming all balance is saved.
def update_savings(data, month):
    plan = data["plans"][month]
    amount = data_manager.read_money("Total currently set aside (CHF, not an extra payment): ")
    plan["savings_saved"] = amount
    print("Savings updated. This does not add an expense or change your balance.")


# Display the available actions for the selected month.
def show_menu(data, month):
    title = data_manager.month_name(month)
    total = data_manager.total_spent(data, month)
    total_text = data_manager.francs(total)
    received = data_manager.total_received(data, month)
    received_text = data_manager.francs(received)
    balance = received - total
    balance_text = data_manager.francs(balance)
    print("\nPOCKET BUDGET | " + title)
    print("Income received: " + received_text)
    print("Spent this month: " + total_text)
    print("Money left from recorded income: " + balance_text)
    print("1  Add an expense")
    print("2  View all transactions by date")
    print("3  Search expenses")
    print("4  View largest expenses first")
    print("5  Edit an expense or income")
    print("6  Delete an expense or income")
    print("7  Monthly dashboard")
    print("8  Save PDF")
    print("9  Set a category budget")
    print("10 Set a monthly savings goal")
    print("11 Open another month")
    print("12 Add income")
    print("13 Filter transactions")
    print("14 Update amount saved")
    print("15 Export transactions to CSV (Excel)")
    print("16 Income by source")
    print("17 Weekly report")
    print("18 Compare with previous month")
    print("0  Exit")


# Run a selected action, save the budget and repeat until Exit.
def main():
    month = choose_file()
    data = data_manager.load_data(month)
    data_manager.save_data(data, month)

    while True:
        show_menu(data, month)
        choice = input("Your choice: ")
        choice = choice.strip()

        if choice == "0":
            print("Goodbye. Your changes are saved.")
            break
        elif choice == "1":
            data_manager.add_expense(data, month)
        elif choice == "2":
            reports.show_transactions(data, month)
        elif choice == "3":
            matches = data_manager.search_expenses(data, month)
            expenses.show_expenses(matches)
        elif choice == "4":
            expenses.sort_expenses(data, month)
        elif choice == "5":
            expenses.edit_transaction(data, month)
        elif choice == "6":
            expenses.delete_transaction(data, month)
        elif choice == "7":
            reports.show_budget(data, month)
        elif choice == "8":
            reports.save_pdf(data, month)
        elif choice == "9":
            set_category_budget(data, month)
        elif choice == "10":
            set_savings_goal(data, month)
        elif choice == "11":
            month = choose_file()
            data = data_manager.load_data(month)
        elif choice == "12":
            data_manager.add_income(data, month)
        elif choice == "13":
            reports.filter_transactions(data, month)
        elif choice == "14":
            update_savings(data, month)
        elif choice == "15":
            reports.save_csv(data, month)
        elif choice == "16":
            reports.show_income_sources(data, month)
        elif choice == "17":
            for line in reports.weekly_report_lines(data, month):
                print(line)
        elif choice == "18":
            for line in reports.comparison_lines(data, month):
                print(line)
        else:
            print("Please choose a number from the menu.")

        data_manager.save_data(data, month)
        if choice in ["1", "5", "6", "9", "10", "12", "14"]:
            warnings = reports.warning_lines(data, month)
            for warning in warnings:
                print(warning)
        input("\nPress Enter for the menu...")

if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nClosed Pocket Budget. Completed actions were saved.")
    except (OSError, data_manager.json.JSONDecodeError) as error:
        print("Could not read or save the budget file:", error)
    except (KeyError, TypeError, ValueError) as error:
        print("The saved budget has missing or invalid fields:", error)
        
