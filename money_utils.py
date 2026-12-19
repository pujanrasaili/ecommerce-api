from decimal import Decimal, ROUND_HALF_UP


def calculate_subtotal(price, quantity):
    return Decimal(str(price)) * quantity


def round_money(amount):
    return float(
        Decimal(str(amount)).quantize(
            Decimal("0.01"),
            rounding=ROUND_HALF_UP
        )
    )
