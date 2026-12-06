from calendar import monthrange
import csv

import data_manager


# Prepare the selected month's income, spending, categories and savings.
def budget_lines(data, month):
    received = data_manager.total_received(data, month)
    spent = data_manager.total_spent(data, month)
    remaining = received - spent
    lines = [
        "Income received: " + data_manager.francs(received),
        "Total spent: " + data_manager.francs(spent),
        "Remaining balance: " + data_manager.francs(remaining),
        "",
        "SPENDING BY CATEGORY",
    ]
    totals = data_manager.category_totals(data, month)
    plan = data["plans"][month]
    budgets = plan["category_budgets"]
    for category in data_manager.CATEGORIES:
        amount = totals[category]
        lines.append(category + " spent: " + data_manager.francs(amount))
        if category in budgets:
            budget = budgets[category]
            left = budget - amount
            lines.append("  Budget: " + data_manager.francs(budget))
            lines.append("  Budget left: " + data_manager.francs(left))
        else:
            lines.append("  Budget: Not set")
    rows = data_manager.monthly_expenses(data, month)
    review_count = 0
    for expense in rows:
        if expense.get("category_review", False):
            review_count = review_count + 1
    if review_count > 0:
        lines.append(f"{review_count} old expense(s) are in Other and need category review.")
    lines = lines + savings_lines(data, month)
    lines = lines + warning_lines(data, month)
    return lines


# Show the personal monthly goal and the user's recorded savings progress.
def savings_lines(data, month):
    plan = data["plans"][month]
    name = plan["savings_name"]
    goal = plan["savings_goal"]
    saved = plan["savings_saved"]
    lines = ["", "MONTHLY SAVINGS"]
    if goal > 0:
        lines.append("Goal name: " + name)
    lines.append("Amount saved: " + data_manager.francs(saved))
    if goal == 0:
        lines.append("Goal: Not set")
        lines.append("Set a goal using option 10 to see progress.")
        return lines
    lines.append("Goal: " + data_manager.francs(goal))
    progress = saved * 100 // goal
    lines.append(f"Progress: {progress}%")
    if saved >= goal:
        lines.append("Savings goal reached!")
    else:
        left = goal - saved
        lines.append("Still to save: " + data_manager.francs(left))
    lines.append("Savings are tracked separately; balance is not reduced again.")
    return lines


# Warn about exceeded category budgets or inconsistent recorded savings.
def warning_lines(data, month):
    lines = []
    totals = data_manager.category_totals(data, month)
    plan = data["plans"][month]
    budgets = plan["category_budgets"]
    for category in data_manager.CATEGORIES:
        if category in budgets:
            spent = totals[category]
            budget = budgets[category]
            if spent > budget:
                over = spent - budget
                money = data_manager.francs(over)
                lines.append(f"WARNING: {category} is over budget by {money}.")
    received = data_manager.total_received(data, month)
    spent = data_manager.total_spent(data, month)
    balance = received - spent
    if balance < 0:
        lines.append("WARNING: Expenses exceed recorded income.")
    saved = plan["savings_saved"]
    if saved > 0 and saved > balance:
        lines.append("WARNING: Recorded savings exceed the remaining balance.")
    return lines


# Prepare a common display record for every income and expense in this month.
def monthly_transactions(data, month):
    rows = []
    expenses = data_manager.monthly_expenses(data, month)
    for expense in expenses:
        row = {
            "id": expense["id"],
            "date": expense["date"],
            "description": expense["description"],
            "amount": expense["amount"],
            "type": "Expense",
            "category": data_manager.expense_category(expense),
            "category_review": expense.get("category_review", False),
        }
        rows.append(row)
    incomes = data_manager.monthly_incomes(data, month)
    for income in incomes:
        row = {
            "id": income["id"],
            "date": income["date"],
            "description": income["source"],
            "amount": income["amount"],
            "type": "Income",
            "category": "",
            "category_review": False,
        }
        rows.append(row)
    return rows


# Sort the display records by date and return readable transaction lines.
def transaction_lines(rows, newest=False):
    rows = sorted(rows, key=data_manager.expense_date, reverse=newest)
    lines = []
    if len(rows) == 0:
        lines.append("No transactions to show.")
    for row in rows:
        number = row["id"]
        when = row["date"]
        kind = row["type"]
        name = row["description"]
        money = data_manager.francs(row["amount"])
        lines.append(f"{when} | {kind} #{number} | {money}")
        detail = "  " + name
        if kind == "Expense":
            detail = detail + " | " + row["category"]
        lines.append(detail)
        if row["category_review"]:
            lines.append("  Old category: please edit this expense.")
    return lines


# Ask for a date order and print the given transaction records.
def print_transactions(rows):
    newest = False
    if len(rows) > 0:
        print("1  Oldest first")
        print("2  Newest first")
        order = data_manager.read_number("Date order: ", 1, 2)
        if order == 2:
            newest = True
    lines = transaction_lines(rows, newest)
    for line in lines:
        print(line)


# Display income and expenses together for the selected month.
def show_transactions(data, month):
    rows = monthly_transactions(data, month)
    print_transactions(rows)


# Keep only expenses, only income or expenses from one chosen category.
def filter_transactions(data, month):
    print("1  Only expenses")
    print("2  Only income")
    print("3  Expenses in one category")
    choice = data_manager.read_number("Filter: ", 1, 3)
    category = ""
    if choice == 3:
        category = data_manager.choose_category()
    rows = monthly_transactions(data, month)
    matches = []
    for row in rows:
        if choice == 1 and row["type"] == "Expense":
            matches.append(row)
        elif choice == 2 and row["type"] == "Income":
            matches.append(row)
        elif choice == 3 and row["type"] == "Expense":
            if row["category"] == category:
                matches.append(row)
    print_transactions(matches)


# Print the prepared budget summary.
def show_budget(data, month):
    lines = budget_lines(data, month)
    for line in lines:
        print(line)


# Write the dashboard and every income and expense to this month's PDF.
def save_pdf(data, month):
    try:
        from reportlab.platypus import SimpleDocTemplate, Preformatted
        from reportlab.lib.styles import getSampleStyleSheet
    except ImportError:
        print("Install PDF support: python -m pip install reportlab (Windows)")
        print("On Mac: python3 -m pip install reportlab")
        return

    path = data_manager.report_path(month)
    title = data_manager.month_name(month)
    lines = ["BUDGET: " + title, ""]
    summary = budget_lines(data, month)
    rows = monthly_transactions(data, month)
    details = ["", "ALL TRANSACTIONS (oldest first)"]
    details = details + transaction_lines(rows)
    lines = lines + summary
    lines = lines + details
    text = "\n".join(lines)

    styles = getSampleStyleSheet()
    normal_style = styles["Normal"]
    content = Preformatted(text, normal_style, maxLineLength=45, splitChars=" ")
    document = SimpleDocTemplate(path, title="Budget - " + title)
    report = [content]
    document.build(report)
    print("Saved PDF: " + path)



def amount_change(current, previous):
    difference = current - previous
    if difference > 0:
        return "Up by " + data_manager.francs(difference)
    if difference < 0:
        return "Down by " + data_manager.francs(-difference)
    return "No change"



def income_source_totals(data, month):
    totals = {}
    incomes = data_manager.monthly_incomes(data, month)
    for income in incomes:
        source = income["source"].strip().lower()
        if source not in totals:
            totals[source] = 0
        amount = income["amount"]
        totals[source] = totals[source] + amount
    return totals



    def income_source_lines(data, month):
    title = data_manager.month_name(month)
    lines = ["INCOME BY SOURCE | " + title]
    totals = income_source_totals(data, month)
    if len(totals) == 0:
        lines.append("No income recorded for this month.")
        return lines
    total = data_manager.total_received(data, month)
    for source in sorted(totals):
        amount = totals[source]
        lines.append(source + ": " + data_manager.francs(amount))
        if total > 0:
            share = amount * 100 // total
            lines.append(f"  Share of income: {share}% (rounded down)")
    lines.append("TOTAL INCOME: " + data_manager.francs(total))
    return lines



    def show_income_sources(data, month):
    lines = income_source_lines(data, month)
    for line in lines:
        print(line)



        def csv_transaction_rows(data, month):
    rows = monthly_transactions(data, month)
    rows = sorted(rows, key=data_manager.expense_date)
    result = []
    for row in rows:
        description = row["description"]
        if description.lstrip().startswith(("=", "+", "-", "@")):
            description = "'" + description
        cents = row["amount"]
        whole = cents // 100
        fraction = cents % 100
        amount = f"{whole}.{fraction:02d}"
        result.append([row["date"], row["type"], row["id"], description, row["category"], amount])
    return result



def save_csv(data, month):
    rows = csv_transaction_rows(data, month)
    if len(rows) == 0:
        print("No transactions to export for this month.")
        return
    filename = "transactions-" + month + ".csv"
    path = data_manager.FOLDER / filename
    try:
        with open(path, "w", newline="", encoding="utf-8-sig") as file:
            writer = csv.writer(file)
            writer.writerow(["Date", "Type", "ID", "Description / Source", "Category", "Amount (CHF)"])
            writer.writerows(rows)
    except OSError as error:
        print("Could not save CSV:", error)
        return
    print(f"Exported {len(rows)} transactions.")
    print("Saved CSV: " + str(path))


def weekly_totals(data, month):
    year = int(month[:4])
    number = int(month[5:])
    days = monthrange(year, number)[1]
    weeks = []
    for start in range(1, days + 1, 7):
        end = min(start + 6, days)
        week = {
            "start": start,
            "end": end,
            "income": 0,
            "expenses": 0,
       }
        weeks.append(week)
    rows = monthly_transactions(data, month)
    for row in rows:
        day = int(row["date"][-2:])
        week_number = (day - 1) // 7
        week = weeks[week_number]
        amount = row["amount"]
        if row["type"] == "Income":
            week["income"] = week["income"] + amount
        else:
            week["expenses"] = week["expenses"] + amount
    return weeks



def weekly_report_lines(data, month):
    title = data_manager.month_name(month)
    lines = ["WEEKLY REPORT | " + title, "Weeks are seven-day groups within this month."]
    weeks = weekly_totals(data, month)
    for number in range(len(weeks)):
        week = weeks[number]
        start = week["start"]
        end = week["end"]
        income = week["income"]
        expenses = week["expenses"]
        difference = income - expenses
        lines.append(f"Week {number + 1} | Days {start}-{end}")
        lines.append("  Income: " + data_manager.francs(income))
        lines.append("  Expenses: " + data_manager.francs(expenses))
        lines.append("  Income minus expenses: " + data_manager.francs(difference))
    income = data_manager.total_received(data, month)
    expenses = data_manager.total_spent(data, month)
    lines.append("MONTH TOTAL")
    lines.append("Income: " + data_manager.francs(income))
    lines.append("Expenses: " + data_manager.francs(expenses))
    lines.append("Remaining balance: " + data_manager.francs(income - expenses))
    return lines



def previous_month(month):
    year = int(month[:4])
    number = int(month[5:])
    if number == 1:
        if year == 1:
            return None
        year = year - 1
        number = 12
    else:
        number = number - 1
    return f"{year:04d}-{number:02d}"


def comparison_lines(data, month):
    previous = previous_month(month)
    lines = ["MONTH COMPARISON | " + data_manager.month_name(month)]
    if previous == None:
        lines.append("There is no earlier month before January 0001.")
        return lines
    label = data_manager.month_name(previous)
    path = data_manager.budget_path(previous)
    if not path.exists():
        lines.append("No saved data for " + label + ".")
        return lines
    try:
        old_data = data_manager.load_data(previous)
        old_income = data_manager.total_received(old_data, previous)
        old_expenses = data_manager.total_spent(old_data, previous)
        old_categories = data_manager.category_totals(old_data, previous)
    except (OSError, ValueError, KeyError, TypeError):
        lines.append("Could not read the saved data for " + label + ".")
        return lines
    lines.append("Previous month: " + label)
    lines.append("Uses recorded totals; a month may still be incomplete.")
    income = data_manager.total_received(data, month)
    expenses = data_manager.total_spent(data, month)
    categories = data_manager.category_totals(data, month)
    lines.append("INCOME")
    lines.append("  Previous: " + data_manager.francs(old_income))
    lines.append("  Selected: " + data_manager.francs(income))
    lines.append("  " + amount_change(income, old_income))
    lines.append("EXPENSES")
    lines.append("  Previous: " + data_manager.francs(old_expenses))
    lines.append("  Selected: " + data_manager.francs(expenses))
    lines.append("  " + amount_change(expenses, old_expenses))
    old_balance = old_income - old_expenses
    balance = income - expenses
    lines.append("BALANCE")
    lines.append("  Previous: " + data_manager.francs(old_balance))
    lines.append("  Selected: " + data_manager.francs(balance))
    lines.append("  " + amount_change(balance, old_balance))
    lines.append("SPENDING BY CATEGORY")
    for category in data_manager.CATEGORIES:
        before = old_categories[category]
        now = categories[category]
        lines.append(category + ": " + data_manager.francs(before) + " -> " + data_manager.francs(now))
        lines.append("  " + amount_change(now, before))
    return lines
