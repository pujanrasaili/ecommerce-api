from models import db, User, Product, CartItem
from testing_utils import ApiTestCase
from flask_jwt_extended import create_access_token


class TestCartOwnership(ApiTestCase):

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
            product = Product(name="Mouse", price=25, stock=20)

            db.session.add_all([first, second, product])
            db.session.commit()

            item = CartItem(
                user_id=first.id,
                product_id=product.id,
                quantity=2
            )
            db.session.add(item)
            db.session.commit()

            self.item_id = item.id
            self.product_id = product.id

            first_token = create_access_token(identity=str(first.id))
            second_token = create_access_token(identity=str(second.id))

        self.first_headers = {
            "Authorization": f"Bearer {first_token}"
        }
        self.second_headers = {
            "Authorization": f"Bearer {second_token}"
        }

    def test_owner_can_view_cart(self):
        response = self.client.get(
            "/api/cart", headers=self.first_headers
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.get_json()["cart"]), 1)

    def test_other_customer_cannot_view_cart_item(self):
        response = self.client.get(
            "/api/cart", headers=self.second_headers
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["cart"], [])

    def test_other_customer_cannot_delete_item(self):
        response = self.client.delete(
            f"/api/cart/{self.item_id}",
            headers=self.second_headers
        )
        self.assertEqual(response.status_code, 404)

    def test_unauthorized_deletion_preserves_item(self):
        self.client.delete(
            f"/api/cart/{self.item_id}",
            headers=self.second_headers
        )

        with self.app.app_context():
            self.assertIsNotNone(
                db.session.get(CartItem, self.item_id)
            )

    def test_owner_can_delete_item(self):
        response = self.client.delete(
            f"/api/cart/{self.item_id}",
            headers=self.first_headers
        )
        self.assertEqual(response.status_code, 200)

        with self.app.app_context():
            self.assertIsNone(
                db.session.get(CartItem, self.item_id)
            )

    def test_cart_totals_are_customer_specific(self):
        first = self.client.get(
            "/api/cart", headers=self.first_headers
        ).get_json()

        second = self.client.get(
            "/api/cart", headers=self.second_headers
        ).get_json()

        self.assertEqual(first["total"], 50)
        self.assertEqual(second["total"], 0)

    def test_cart_deletion_requires_authentication(self):
        response = self.client.delete(
            f"/api/cart/{self.item_id}"
        )
        self.assertEqual(response.status_code, 401)

    def test_customers_have_independent_quantities(self):
        response = self.client.post(
            "/api/cart",
            json={
                "product_id": self.product_id,
                "quantity": 3
            },
            headers=self.second_headers
        )
        self.assertEqual(response.status_code, 201)

        first = self.client.get(
            "/api/cart", headers=self.first_headers
        ).get_json()

        second = self.client.get(
            "/api/cart", headers=self.second_headers
        ).get_json()

        self.assertEqual(first["cart"][0]["quantity"], 2)
        self.assertEqual(second["cart"][0]["quantity"], 3)
