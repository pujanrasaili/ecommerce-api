import unittest

from models import db, Product
from testing_utils import ApiTestCase


class TestApplication(ApiTestCase):

    def test_application_initialization(self):
        self.assertTrue(self.app.testing)

    def test_isolated_database_configuration(self):
        self.assertEqual(
            self.app.config["SQLALCHEMY_DATABASE_URI"],
            "sqlite:///:memory:"
        )

    def test_empty_product_catalogue(self):
        response = self.client.get("/api/products")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["products"], [])
        self.assertEqual(response.get_json()["total"], 0)

    def test_product_listing(self):
        with self.app.app_context():
            db.session.add(Product(
                name="Wireless Mouse",
                price=25.99,
                stock=10,
                category="Electronics"
            ))
            db.session.commit()

        response = self.client.get("/api/products")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["total"], 1)
        self.assertEqual(
            response.get_json()["products"][0]["name"],
            "Wireless Mouse"
        )

    def test_cart_requires_authentication(self):
        response = self.client.get("/api/cart")
        self.assertEqual(response.status_code, 401)

    def test_orders_require_authentication(self):
        response = self.client.get("/api/orders")
        self.assertEqual(response.status_code, 401)

    def test_product_creation_requires_authentication(self):
        response = self.client.post("/api/products", json={
            "name": "Test Product",
            "price": 10
        })
        self.assertEqual(response.status_code, 401)

    def test_unknown_endpoint(self):
        response = self.client.get("/api/unknown")
        self.assertEqual(response.status_code, 404)


if __name__ == "__main__":
    unittest.main()
