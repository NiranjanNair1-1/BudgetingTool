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

