from models import db, User, CartItem, Product
from flask_jwt_extended import create_access_token
from testing_utils import ApiTestCase


class TestCartUpdates(ApiTestCase):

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



    def update(self, quantity, headers=None):
        return self.client.put(
            f"/api/cart/{self.item_id}",
            json={"quantity": quantity},
            headers=headers if headers is not None else self.first_headers
        )

    def test_increase_quantity(self):
        response = self.update(5)
        self.assertEqual(response.status_code, 200)

        with self.app.app_context():
            item = db.session.get(CartItem, self.item_id)
            self.assertEqual(item.quantity, 5)

    def test_decrease_quantity(self):
        self.assertEqual(self.update(1).status_code, 200)

    def test_invalid_update_quantity(self):
        for value in (0, -1, True, "3", 1.5, None):
            with self.subTest(value=value):
                self.assertEqual(self.update(value).status_code, 400)

    def test_quantity_exceeds_available_stock(self):
        self.assertEqual(self.update(21).status_code, 400)

    def test_quantity_equal_to_available_stock(self):
        self.assertEqual(self.update(20).status_code, 200)

    def test_other_customer_cannot_update_item(self):
        response = self.update(5, self.second_headers)
        self.assertEqual(response.status_code, 404)

    def test_update_requires_authentication(self):
        self.assertEqual(self.update(5, {}).status_code, 401)

    def test_rejected_update_preserves_quantity(self):
        self.update(100)

        with self.app.app_context():
            item = db.session.get(CartItem, self.item_id)
            self.assertEqual(item.quantity, 2)

    def test_update_does_not_reduce_stock(self):
        self.update(5)

        with self.app.app_context():
            product = db.session.get(Product, self.product_id)
            self.assertEqual(product.stock, 20)

    def test_cart_total_changes_after_update(self):
        self.update(4)

        response = self.client.get(
            "/api/cart", headers=self.first_headers
        )

        self.assertEqual(response.get_json()["total"], 100)
