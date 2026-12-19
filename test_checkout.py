from unittest.mock import patch
from sqlalchemy.exc import SQLAlchemyError
from flask_jwt_extended import create_access_token

from models import db, User, Product, CartItem, Order
from testing_utils import ApiTestCase


class TestCheckoutIntegrity(ApiTestCase):

    def setUp(self):
        super().setUp()

        with self.app.app_context():
            user = User(
                username="customer",
                email="customer@example.com",
                password="unused-test-placeholder",
                role="customer"
            )

            product = Product(
                name="Keyboard", price=50, stock=10
            )

            db.session.add_all([user, product])
            db.session.commit()

            self.user_id = user.id
            self.product_id = product.id

            token = create_access_token(identity=str(user.id))

        self.headers = {"Authorization": f"Bearer {token}"}

    def seed_cart(self, quantity):
        with self.app.app_context():
            db.session.add(CartItem(
                user_id=self.user_id,
                product_id=self.product_id,
                quantity=quantity
            ))
            db.session.commit()

    def checkout(self):
        return self.client.post(
            "/api/orders", headers=self.headers
        )

    def test_successful_checkout(self):
        self.seed_cart(3)
        response = self.checkout()

        self.assertEqual(response.status_code, 201)
        self.assertEqual(
            response.get_json()["order"]["total_price"], 150
        )

    def test_checkout_reduces_stock(self):
        self.seed_cart(3)
        self.assertEqual(self.checkout().status_code, 201)

        with self.app.app_context():
            product = db.session.get(Product, self.product_id)
            self.assertEqual(product.stock, 7)

    def test_checkout_clears_cart(self):
        self.seed_cart(2)
        self.checkout()

        with self.app.app_context():
            self.assertEqual(CartItem.query.count(), 0)

    def test_empty_cart_rejected(self):
        self.assertEqual(self.checkout().status_code, 400)

    def test_negative_stored_quantity_rejected(self):
        self.seed_cart(-5)
        self.assertEqual(self.checkout().status_code, 400)

        with self.app.app_context():
            product = db.session.get(Product, self.product_id)
            self.assertEqual(product.stock, 10)
            self.assertEqual(Order.query.count(), 0)

    def test_zero_stored_quantity_rejected(self):
        self.seed_cart(0)
        self.assertEqual(self.checkout().status_code, 400)

    def test_insufficient_stock(self):
        self.seed_cart(11)
        self.assertEqual(self.checkout().status_code, 400)

        with self.app.app_context():
            self.assertEqual(Order.query.count(), 0)
            self.assertEqual(CartItem.query.count(), 1)

    def test_exact_stock_checkout(self):
        self.seed_cart(10)
        self.assertEqual(self.checkout().status_code, 201)

        with self.app.app_context():
            product = db.session.get(Product, self.product_id)
            self.assertEqual(product.stock, 0)

    def test_duplicate_cart_rows_cannot_oversell(self):
        self.seed_cart(6)
        self.seed_cart(6)

        self.assertEqual(self.checkout().status_code, 400)

        with self.app.app_context():
            product = db.session.get(Product, self.product_id)
            self.assertEqual(product.stock, 10)
            self.assertEqual(Order.query.count(), 0)
            self.assertEqual(CartItem.query.count(), 2)

    def test_database_failure_rolls_back_checkout(self):
        self.seed_cart(3)

        with patch.object(
            db.session,
            "commit",
            side_effect=SQLAlchemyError("Simulated failure")
        ):
            response = self.checkout()

        self.assertEqual(response.status_code, 500)

        with self.app.app_context():
            product = db.session.get(Product, self.product_id)
            self.assertEqual(product.stock, 10)
            self.assertEqual(Order.query.count(), 0)
            self.assertEqual(CartItem.query.count(), 1)

    def test_repeated_checkout_does_not_create_extra_order(self):
        self.seed_cart(2)

        self.assertEqual(self.checkout().status_code, 201)
        self.assertEqual(self.checkout().status_code, 400)

        with self.app.app_context():
            self.assertEqual(Order.query.count(), 1)
