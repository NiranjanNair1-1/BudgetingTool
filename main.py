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
    