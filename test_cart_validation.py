from models import db, User, Product, CartItem
from testing_utils import ApiTestCase
from flask_jwt_extended import create_access_token


class TestCartValidation(ApiTestCase):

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

            self.product_id = product.id
            token = create_access_token(identity=str(user.id))

        self.headers = {"Authorization": f"Bearer {token}"}

    def add_item(self, **overrides):
        data = {
            "product_id": self.product_id,
            "quantity": 1
        }
        data.update(overrides)

        return self.client.post(
            "/api/cart", json=data, headers=self.headers
        )

    def test_valid_quantity(self):
        self.assertEqual(self.add_item(quantity=2).status_code, 201)

    def test_negative_quantity(self):
        self.assertEqual(self.add_item(quantity=-1).status_code, 400)

    def test_zero_quantity(self):
        self.assertEqual(self.add_item(quantity=0).status_code, 400)

    def test_fractional_quantity(self):
        self.assertEqual(self.add_item(quantity=1.5).status_code, 400)

    def test_string_quantity(self):
        self.assertEqual(self.add_item(quantity="2").status_code, 400)

    def test_boolean_quantity(self):
        self.assertEqual(self.add_item(quantity=True).status_code, 400)

    def test_oversized_quantity(self):
        self.assertEqual(
            self.add_item(quantity=1000001).status_code, 400
        )

    def test_invalid_product_id(self):
        for value in (-1, 0, True, "1", 1.5):
            with self.subTest(value=value):
                self.assertEqual(
                    self.add_item(product_id=value).status_code, 400
                )

    def test_nonexistent_product(self):
        self.assertEqual(
            self.add_item(product_id=99999).status_code, 404
        )

    def test_invalid_quantity_not_saved(self):
        self.add_item(quantity=-5)

        with self.app.app_context():
            self.assertEqual(CartItem.query.count(), 0)
