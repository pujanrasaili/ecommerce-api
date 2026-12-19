from models import db, User, Product
from testing_utils import ApiTestCase
from flask_jwt_extended import create_access_token


class TestProductUpdates(ApiTestCase):

    def setUp(self):
        super().setUp()

        with self.app.app_context():
            admin = User(
                username="admin",
                email="admin@example.com",
                password="unused-test-placeholder",
                role="admin"
            )
            product = Product(name="Keyboard", price=50, stock=10)

            db.session.add_all([admin, product])
            db.session.commit()

            self.product_id = product.id
            token = create_access_token(identity=str(admin.id))

        self.headers = {"Authorization": f"Bearer {token}"}
        self.url = f"/api/products/{self.product_id}"

    def update(self, data):
        return self.client.put(
            self.url, json=data, headers=self.headers
        )

    def test_valid_partial_update(self):
        response = self.update({"price": 75})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["product"]["price"], 75)

    def test_primary_key_cannot_be_modified(self):
        self.assertEqual(self.update({"id": 999}).status_code, 400)

    def test_unknown_field_rejected(self):
        self.assertEqual(self.update({"unknown": "value"}).status_code, 400)

    def test_negative_price_rejected(self):
        self.assertEqual(self.update({"price": -100}).status_code, 400)

    def test_negative_stock_rejected(self):
        self.assertEqual(self.update({"stock": -10}).status_code, 400)

    def test_empty_update_rejected(self):
        self.assertEqual(self.update({}).status_code, 400)

    def test_invalid_update_preserves_product(self):
        self.update({"price": -100, "name": "Changed"})

        with self.app.app_context():
            product = db.session.get(Product, self.product_id)
            self.assertEqual(product.price, 50)
            self.assertEqual(product.name, "Keyboard")

    def test_zero_stock_allowed(self):
        response = self.update({"stock": 0})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["product"]["stock"], 0)
