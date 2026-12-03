from decimal import Decimal


# Format integer cents as readable CHF money.
def francs(cents):
    amount = Decimal(cents)
    amount = amount / 100
    money_text = f"CHF {amount:,.2f}"
    return money_text
