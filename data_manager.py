from decimal import Decimal, InvalidOperation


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
