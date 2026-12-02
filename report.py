def show_budget(data, month):
    lines = budget_lines(data, month)
    for line in lines:
        print(line)


def expense_lines(data, month):
    lines = ["", "EXPENSES"]
    rows = data_manager.monthly_expenses(data, month)
    rows = sorted(rows, key=data_manager.expense_date)
    if len(rows) == 0:
        lines.append("No expenses recorded.")
    for expense in rows:
        name = expense["description"]
        when = expense["date"]
        group = expense["group"]
        category = data_manager.category_name(group)
        amount = expense["amount"]
        money = data_manager.francs(amount)
        lines.append(f"{when}: {name} | {category} | {money}")
    return lines