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


# Replace a record's details while keeping its ID.
def edit_expense(data, month):
    view_expenses(data, month)
    expense = find_expense(data, month)
    if expense == None:
        return
    when = expense["date"]
    day_text = when[-2:]
    day = int(day_text)
    number = expense["id"]
    replacement = data_manager.read_expense(month, number, day)
    expense["description"] = replacement["description"]
    expense["amount"] = replacement["amount"]
    expense["date"] = replacement["date"]
    expense["category"] = replacement["category"]
    if "category_review" in expense:
        del expense["category_review"]
    print("Expense updated.")


# Remove a found expense after confirmation.
def delete_expense(data, month):
    view_expenses(data, month)
    expense = find_expense(data, month)
    if expense == None:
        return
    answer = input("Type y to delete, or press Enter to cancel: ")
    if answer != "y":
        print("Deletion cancelled.")
        return
    rows = data["expenses"]
    rows.remove(expense)
    print("Expense deleted.")


# Replace an income payment's details while keeping its permanent ID.
def edit_income(data, month):
    rows = data_manager.monthly_incomes(data, month)
    show_incomes(rows)
    income = find_income(data, month)
    if income == None:
        return
    day_text = income["date"][-2:]
    day = int(day_text)
    replacement = data_manager.read_income(month, income["id"], day)
    if replacement == None:
        return
    income["source"] = replacement["source"]
    income["amount"] = replacement["amount"]
    income["date"] = replacement["date"]
    print("Income updated.")


# Remove a received payment only after the user confirms.
def delete_income(data, month):
    rows = data_manager.monthly_incomes(data, month)
    show_incomes(rows)
    income = find_income(data, month)
    if income == None:
        return
    answer = input("Type y to delete, or press Enter to cancel: ")
    if answer != "y":
        print("Deletion cancelled.")
        return
    data["incomes"].remove(income)
    print("Income deleted.")


# Let the user edit either an expense or an income payment.
def edit_transaction(data, month):
    print("1  Expense")
    print("2  Income")
    choice = data_manager.read_number("Entry type: ", 1, 2)
    if choice == 1:
        edit_expense(data, month)
    else:
        edit_income(data, month)


# Let the user delete either an expense or an income payment.
def delete_transaction(data, month):
    print("1  Expense")
    print("2  Income")
    choice = data_manager.read_number("Entry type: ", 1, 2)
    if choice == 1:
        delete_expense(data, month)
    else:
        delete_income(data, month)
