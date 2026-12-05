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
