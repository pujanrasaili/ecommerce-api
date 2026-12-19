from models import db, User, Product
from testing_utils import ApiTestCase
from flask_jwt_extended import create_access_token
from werkzeug.security import generate_password_hash


class TestProductCreation(ApiTestCase):

    def setUp(self):
        super().setUp()

        with self.app.app_context():
            admin = User(
                username="administrator",
                email="admin@example.com",
                password=generate_password_hash("TestPassword123!"),
                role="admin"
            )
            db.session.add(admin)
            db.session.commit()
            token = create_access_token(identity=str(admin.id))

        self.headers = {"Authorization": f"Bearer {token}"}

    def create_product(self, **overrides):
        data = {
            "name": "Keyboard",
            "price": 49.99,
            "stock": 10,
            "category": "Electronics"
        }
        data.update(overrides)
        return self.client.post(
            "/api/products", json=data, headers=self.headers
        )

    def test_valid_product(self):
        response = self.create_product()
        self.assertEqual(response.status_code, 201)

    def test_negative_price(self):
        self.assertEqual(self.create_product(price=-10).status_code, 400)

    def test_zero_price(self):
        self.assertEqual(self.create_product(price=0).status_code, 400)

    def test_string_price(self):
        self.assertEqual(self.create_product(price="50").status_code, 400)

    def test_boolean_price(self):
        self.assertEqual(self.create_product(price=True).status_code, 400)

    def test_nan_price(self):
        self.assertEqual(
            self.create_product(price=float("nan")).status_code, 400
        )

    def test_infinite_price(self):
        self.assertEqual(
            self.create_product(price=float("inf")).status_code, 400
        )

    def test_negative_stock(self):
        self.assertEqual(self.create_product(stock=-1).status_code, 400)

    def test_fractional_stock(self):
        self.assertEqual(self.create_product(stock=1.5).status_code, 400)

    def test_blank_name(self):
        self.assertEqual(self.create_product(name=" ").status_code, 400)

    def test_oversized_name(self):
        self.assertEqual(self.create_product(name="a" * 101).status_code, 400)

    def test_oversized_description(self):
        self.assertEqual(
            self.create_product(description="a" * 501).status_code, 400
        )

    def test_invalid_category(self):
        self.assertEqual(self.create_product(category=123).status_code, 400)

    def test_unsupported_field(self):
        self.assertEqual(self.create_product(id=999).status_code, 400)

    def test_invalid_product_not_saved(self):
        self.create_product(price=-10)

        with self.app.app_context():
            self.assertEqual(Product.query.count(), 0)
