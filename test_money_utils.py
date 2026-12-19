import unittest
from decimal import Decimal
from money_utils import calculate_subtotal, round_money


class TestMoneyCalculations(unittest.TestCase):

    def test_decimal_subtotal(self):
        self.assertEqual(
            calculate_subtotal(0.1, 3),
            Decimal("0.3")
        )

    def test_fractional_price(self):
        self.assertEqual(
            calculate_subtotal(19.99, 3),
            Decimal("59.97")
        )

    def test_half_up_rounding(self):
        self.assertEqual(round_money("2.675"), 2.68)

    def test_rounding_down(self):
        self.assertEqual(round_money("10.124"), 10.12)

    def test_zero_amount(self):
        self.assertEqual(round_money(0), 0.0)

    def test_combined_subtotals(self):
        total = (
            calculate_subtotal(0.1, 3)
            + calculate_subtotal(0.2, 2)
        )
        self.assertEqual(round_money(total), 0.70)

    def test_large_quantity(self):
        self.assertEqual(
            round_money(calculate_subtotal(99.99, 1000)),
            99990.0
        )

    def test_round_money_returns_numeric_value(self):
        self.assertIsInstance(round_money("19.99"), float)
