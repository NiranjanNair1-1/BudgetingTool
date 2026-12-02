def show_budget(data, month):
    lines = budget_lines(data, month)
    for line in lines:
        print(line)