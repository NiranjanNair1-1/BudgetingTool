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
