import data_manager


# Print each expense using the shared category and money helpers.
def show_expenses(rows):
    if len(rows) == 0:
        print("No expenses to show.")
    for expense in rows:
        number = expense["id"]
        name = expense["description"]
        when = expense["date"]
        category = data_manager.expense_category(expense)
        amount = expense["amount"]
        money = data_manager.francs(amount)
        print(f"#{number}  {name}")
        print(f"   {when} | {money} | {category}")
        if expense.get("category_review", False):
            print("   Old category: please edit and choose the correct category.")


# Print received payments so the user can select one to edit or delete.
def show_incomes(rows):
    if len(rows) == 0:
        print("No income to show.")
    for income in rows:
        number = income["id"]
        source = income["source"]
        when = income["date"]
        amount = income["amount"]
        money = data_manager.francs(amount)
        print(f"#{number}  {source}")
        print(f"   {when} | {money} | Income")


# Show the selected month's expenses in date order.
def view_expenses(data, month):
    rows = data_manager.monthly_expenses(data, month)
    rows = sorted(rows, key=data_manager.expense_date)
    show_expenses(rows)


# Show the selected month's largest expenses first.
def sort_expenses(data, month):
    rows = data_manager.monthly_expenses(data, month)
    rows = sorted(rows, key=data_manager.expense_amount, reverse=True)
    show_expenses(rows)


# Find an ID in the displayed records; zero cancels the selection.
def find_record(rows, next_id):
    if len(rows) == 0:
        return None
    number = data_manager.read_number("Entry ID (0 to cancel): ", 0, next_id - 1)
    if number == 0:
        return None
    for record in rows:
        if record["id"] == number:
            return record
    print("That ID was not found in this month.")
    return None


# Find an expense in the selected month.
def find_expense(data, month):
    rows = data_manager.monthly_expenses(data, month)
    return find_record(rows, data["next_id"])


# Find an income payment in the selected month.
def find_income(data, month):
    rows = data_manager.monthly_incomes(data, month)
    return find_record(rows, data["next_id"])
