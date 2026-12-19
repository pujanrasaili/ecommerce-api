from flask_jwt_extended import create_access_token
from models import db, User, Order
from testing_utils import ApiTestCase


class TestOrderOwnership(ApiTestCase):

    def setUp(self):
        super().setUp()

        with self.app.app_context():
            first = User(
                username="customer1",
                email="first@example.com",
                password="unused-test-placeholder",
                role="customer"
            )

            second = User(
                username="customer2",
                email="second@example.com",
                password="unused-test-placeholder",
                role="customer"
            )

            db.session.add_all([first, second])
            db.session.commit()

            first_order = Order(
                user_id=first.id,
                total_price=150
            )

            second_order = Order(
                user_id=second.id,
                total_price=250
            )

            db.session.add_all([first_order, second_order])
            db.session.commit()

            self.first_order_id = first_order.id
            self.second_order_id = second_order.id

            first_token = create_access_token(identity=str(first.id))
            second_token = create_access_token(identity=str(second.id))

        self.first_headers = {
            "Authorization": f"Bearer {first_token}"
        }

        self.second_headers = {
            "Authorization": f"Bearer {second_token}"
        }

    def test_customer_can_view_own_order(self):
        response = self.client.get(
            f"/api/orders/{self.first_order_id}",
            headers=self.first_headers
        )
        self.assertEqual(response.status_code, 200)

    def test_customer_cannot_view_another_order(self):
        response = self.client.get(
            f"/api/orders/{self.second_order_id}",
            headers=self.first_headers
        )
        self.assertEqual(response.status_code, 404)

    def test_first_customer_order_history(self):
        response = self.client.get(
            "/api/orders", headers=self.first_headers
        )
        self.assertEqual(response.status_code, 200)

        orders = response.get_json()["orders"]

        self.assertEqual(len(orders), 1)
        self.assertEqual(orders[0]["id"], self.first_order_id)

    def test_second_customer_order_history(self):
        response = self.client.get(
            "/api/orders", headers=self.second_headers
        )

        orders = response.get_json()["orders"]

        self.assertEqual(len(orders), 1)
        self.assertEqual(orders[0]["id"], self.second_order_id)

    def test_order_details_require_authentication(self):
        response = self.client.get(
            f"/api/orders/{self.first_order_id}"
        )
        self.assertEqual(response.status_code, 401)

    def test_nonexistent_order_returns_404(self):
        response = self.client.get(
            "/api/orders/999999",
            headers=self.first_headers
        )
        self.assertEqual(response.status_code, 404)

    def test_order_history_requires_authentication(self):
        response = self.client.get("/api/orders")
        self.assertEqual(response.status_code, 401)

    def test_order_totals_remain_customer_specific(self):
        first = self.client.get(
            "/api/orders", headers=self.first_headers
        ).get_json()["orders"]

        second = self.client.get(
            "/api/orders", headers=self.second_headers
        ).get_json()["orders"]

        self.assertEqual(first[0]["total_price"], 150)
        self.assertEqual(second[0]["total_price"], 250)
