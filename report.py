import data_manager


# Calculate spending limits and prepare readable budget lines.
def budget_lines(data, month):
    income = data_manager.monthly_income(data, month)
    plans = data["plans"]
    plan = plans[month]
    split = plan["split"]
    needs_percent = split[0]
    wants_percent = split[1]
    savings_percent = split[2]
    needs_share = income * needs_percent
    needs_limit = needs_share // 100
    wants_share = income * wants_percent
    wants_limit = wants_share // 100
    spending_limits = needs_limit + wants_limit
    savings_target = income - spending_limits

    spent = data_manager.total_spent(data, month)
    needs_spent = 0
    rows = data_manager.monthly_expenses(data, month)
    for expense in rows:
        if expense["group"] == "Needs":
            amount = expense["amount"]
            needs_spent = needs_spent + amount
    wants_spent = spent - needs_spent
    remaining = income - spent

    income_text = data_manager.francs(income)
    spent_text = data_manager.francs(spent)
    remaining_text = data_manager.francs(remaining)
    needs_text = data_manager.francs(needs_spent)
    wants_text = data_manager.francs(wants_spent)
    needs_limit_text = data_manager.francs(needs_limit)
    wants_limit_text = data_manager.francs(wants_limit)
    savings_text = data_manager.francs(savings_target)

    lines = []
    lines.append("Monthly income: " + income_text)
    lines.append("Total spent: " + spent_text)
    lines.append("Money left: " + remaining_text)
    lines.append("")
    lines.append(f"Essentials ({needs_percent}%): {needs_text} of {needs_limit_text}")
    lines.append(f"Extras ({wants_percent}%): {wants_text} of {wants_limit_text}")
    lines.append(f"Savings target ({savings_percent}%): {savings_text}")
    if needs_spent > needs_limit:
        lines.append("Essentials spending is over budget.")
    if wants_spent > wants_limit:
        lines.append("Extras spending is over budget.")
    if remaining < savings_target:
        lines.append("Money left is below the savings target.")
    return lines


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


def save_pdf(data, month):
    try:
        from reportlab.platypus import SimpleDocTemplate, Preformatted
        from reportlab.lib.styles import getSampleStyleSheet
    except ImportError:
        print("Install PDF support: python3 -m pip install reportlab")
        return

    path = data_manager.report_path(month)
    title = data_manager.month_name(month)
    lines = ["BUDGET: " + title, ""]
    summary = budget_lines(data, month)
    details = expense_lines(data, month)
    lines = lines + summary
    lines = lines + details
    text = "\n".join(lines)

    styles = getSampleStyleSheet()
    normal_style = styles["Normal"]
    content = Preformatted(text, normal_style, maxLineLength=45)
    document = SimpleDocTemplate(path, title="Budget - " + title)
    report = [content]
    document.build(report)
    print("Saved PDF: " + path)
