from models import db, User, Product, CartItem
from testing_utils import ApiTestCase
from flask_jwt_extended import create_access_token


class TestCartStock(ApiTestCase):

    def setUp(self):
        super().setUp()

        with self.app.app_context():
            user = User(
                username="customer",
                email="customer@example.com",
                password="unused-test-placeholder",
                role="customer"
            )
            product = Product(name="Keyboard", price=50, stock=10)

            db.session.add_all([user, product])
            db.session.commit()

            self.product_id = product.id
            token = create_access_token(identity=str(user.id))

        self.headers = {"Authorization": f"Bearer {token}"}

    def add(self, quantity):
        return self.client.post(
            "/api/cart",
            json={
                "product_id": self.product_id,
                "quantity": quantity
            },
            headers=self.headers
        )

    def test_quantity_equal_to_stock(self):
        self.assertEqual(self.add(10).status_code, 201)

    def test_quantity_exceeds_stock(self):
        self.assertEqual(self.add(11).status_code, 400)

    def test_combined_quantity_exceeds_stock(self):
        self.assertEqual(self.add(6).status_code, 201)
        self.assertEqual(self.add(5).status_code, 400)

    def test_combined_quantity_equal_to_stock(self):
        self.assertEqual(self.add(6).status_code, 201)
        self.assertEqual(self.add(4).status_code, 201)

    def test_rejected_addition_preserves_quantity(self):
        self.add(6)
        self.add(5)

        with self.app.app_context():
            item = CartItem.query.first()
            self.assertEqual(item.quantity, 6)

    def test_out_of_stock_product(self):
        with self.app.app_context():
            product = db.session.get(Product, self.product_id)
            product.stock = 0
            db.session.commit()

        self.assertEqual(self.add(1).status_code, 400)

    def test_cart_does_not_reduce_inventory(self):
        self.add(5)

        with self.app.app_context():
            product = db.session.get(Product, self.product_id)
            self.assertEqual(product.stock, 10)
