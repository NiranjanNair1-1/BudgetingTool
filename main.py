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
    print("0  Exit")
    