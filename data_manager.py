from decimal import Decimal, InvalidOperation
from datetime import date

CATEGORIES = ["Groceries", "Transport", "Rent", "Leisure", "Other"]


# Read a valid CHF amount and return it as whole cents.
def read_money(question):
    while True:
        text = input(question)
        text = text.strip()
        text = text.replace(",", ".")
        parts = text.partition(".")
        decimal_text = parts[2]
        decimal_places = len(decimal_text)

        try:
            amount = Decimal(text)

            if amount.is_finite():
                if amount >= 0 and amount < 1_000_000_000_000:
                    rounded_amount = round(amount, 2)

                    if amount == rounded_amount and decimal_places <= 2:
                        cents = rounded_amount * 100
                        total_cents = int(cents)
                        return total_cents

        except InvalidOperation:
            pass

        print("Please enter an amount such as 40 or 12.50.")


# Format integer cents as readable CHF money.
def francs(cents):
    amount = Decimal(cents)
    amount = amount / 100
    money_text = f"CHF {amount:,.2f}"
    return money_text


# Ask for a valid month and year, using today's defaults.
def choose_month():
    today = date.today()
    default_month = today.month
    default_year = today.year
    while True:
        month_prompt = f"Month number (1-12) [Enter = {default_month}]: "
        number = input(month_prompt)
        number = number.strip()
        if number == "":
            number = str(default_month)
        try:
            month_number = int(number)
            if 1 <= month_number <= 12:
                break
        except ValueError:
            pass
        print("Please enter a month number from 1 to 12, such as 4 for April.")

    while True:
        year_prompt = f"Year [Enter = {default_year}]: "
        year = input(year_prompt)
        year = year.strip()
        if year == "":
            year = str(default_year)
        try:
            year_number = int(year)
            selected_date = date(year_number, month_number, 1)
            selected_month = selected_date.strftime("%Y-%m")
            return selected_month
        except ValueError:
            print("Please enter a year from 1 to 9999.")


# Return a record's category, including Other for old uncategorised records.
def expense_category(expense):
    category = expense.get("category", "Other")
    if category not in CATEGORIES:
        category = "Other"
    return category


# Return only the selected month's recorded income payments.
def monthly_incomes(data, month):
    rows = []
    incomes = data["incomes"]
    for income in incomes:
        when = income["date"]
        if when.startswith(month):
            rows.append(income)
    return rows


# Ask the user to select one of the five fixed expense categories.
def choose_category():
    for number in range(1, len(CATEGORIES) + 1):
        category = CATEGORIES[number - 1]
        print(f"{number}  {category}")

    while True:
        answer = input("Category number: ")
        try:
            number = int(answer)
            if 1 <= number <= len(CATEGORIES):
                category = CATEGORIES[number - 1]
                return category
        except ValueError:
            pass
        print(f"Please enter a whole number from 1 to {len(CATEGORIES)}.")


# Keep asking until the user enters a whole number in the allowed range.
def read_number(question, minimum, maximum):
    while True:
        answer = input(question)
        try:
            number = int(answer)
            if minimum <= number <= maximum:
                return number
        except ValueError:
            pass
        print(f"Please enter a whole number from {minimum} to {maximum}.")


# Turn a YYYY-MM key into a readable month and year.
def month_name(month):
    first_day_text = month + "-01"
    first_day = date.fromisoformat(first_day_text)
    readable_month = first_day.strftime("%B %Y")
    return readable_month


# Build the selected month's JSON file location.
def budget_path(month):
    filename = f"{month}.json"
    path = BUDGET_FOLDER / filename
    return path


# List the valid month files available to open.
def saved_months():
    months = []
    paths = BUDGET_FOLDER.glob("*.json")
    for path in paths:
        if path.is_file():
            month = path.stem
            try:
                month_name(month)
            except ValueError:
                continue
            months.append(month)
    months = sorted(months)
    return months

# Add spending separately for each of the five categories.
def category_totals(data, month):
    totals = {}
    for category in CATEGORIES:
        totals[category] = 0
    rows = monthly_expenses(data, month)
    for expense in rows:
        category = expense_category(expense)
        amount = expense["amount"]
        totals[category] = totals[category] + amount
    return totals


# Collect an income dictionary, rejecting dates that have not happened yet.
def read_income(month, income_id, default_day):
    this_month = current_month()
    if month > this_month:
        print("Choose this month or an earlier month to record received income.")
        return
    source = input("Income source (job, family, scholarship): ")
    source = source.strip()
    while source == "":
        source = input("Please enter the income source: ")
        source = source.strip()
    amount = read_money("Amount received (CHF): ")
    today = date.today()
    while True:
        when = read_day(month, default_day)
        received_date = date.fromisoformat(when)
        if received_date <= today:
            break
        print("Use the day the payment arrived, not a future date.")
    income = {
        "id": income_id,
        "source": source,
        "amount": amount,
        "date": when,
    }
    return income


# Collect and return one expense dictionary.
def read_expense(month, expense_id, default_day):
    description = input("What did you pay for? ")
    description = description.strip()
    while description == "":
        description = input("Please give it a name: ")
        description = description.strip()
    amount = read_money("How much (CHF)? ")
    category = choose_category()
    when = read_day(month, default_day)
    expense = {
        "id": expense_id,
        "date": when,
        "description": description,
        "category": category,
        "amount": amount,
    }
    return expense


# Collect an expense, add it with a unique ID, and save it.
def add_expense(data, month):
    day = 1
    this_month = current_month()
    if month == this_month:
        today = date.today()
        day = today.day
    expense_id = data["next_id"]
    expense = read_expense(month, expense_id, day)
    all_expenses = data["expenses"]
    all_expenses.append(expense)
    next_number = expense_id + 1
    data["next_id"] = next_number
    save_data(data, month)
    description = expense["description"]
    amount = expense["amount"]
    amount_text = francs(amount)
    message = f"\nSaved #{expense_id}: {description} - {amount_text}"
    print(message)


# Add a received payment with a permanent ID and save the month.
def add_income(data, month):
    day = 1
    if month == current_month():
        day = date.today().day
    income_id = data["next_id"]
    income = read_income(month, income_id, day)
    if income == None:
        return
    incomes = data["incomes"]
    incomes.append(income)
    data["next_id"] = income_id + 1
    save_data(data, month)
    source = income["source"]
    amount = income["amount"]
    when = income["date"]
    money = francs(amount)
    print(f"Saved income: {source} - {money} on {when}")
