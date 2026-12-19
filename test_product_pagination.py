from models import db, Product
from testing_utils import ApiTestCase


class TestProductPagination(ApiTestCase):

    def setUp(self):
        super().setUp()

        with self.app.app_context():
            db.session.add_all([
                Product(name="Keyboard", price=50, stock=10,
                        category="Electronics"),
                Product(name="Mouse", price=25, stock=20,
                        category="Electronics"),
                Product(name="Notebook", price=5, stock=30,
                        category="Stationery")
            ])
            db.session.commit()

    def test_default_pagination(self):
        response = self.client.get("/api/products")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["total"], 3)

    def test_first_page(self):
        data = self.client.get(
            "/api/products?page=1&per_page=2"
        ).get_json()
        self.assertEqual(len(data["products"]), 2)
        self.assertEqual(data["pages"], 2)

    def test_second_page(self):
        data = self.client.get(
            "/api/products?page=2&per_page=2"
        ).get_json()
        self.assertEqual(len(data["products"]), 1)
        self.assertEqual(data["products"][0]["name"], "Notebook")

    def test_invalid_page(self):
        for value in ("0", "-1", "abc", "1000001"):
            with self.subTest(value=value):
                response = self.client.get(
                    f"/api/products?page={value}"
                )
                self.assertEqual(response.status_code, 400)

    def test_invalid_page_size(self):
        for value in ("0", "-1", "abc", "101"):
            with self.subTest(value=value):
                response = self.client.get(
                    f"/api/products?per_page={value}"
                )
                self.assertEqual(response.status_code, 400)

    def test_category_filter(self):
        data = self.client.get(
            "/api/products?category=electronics"
        ).get_json()
        self.assertEqual(data["total"], 2)

    def test_search_filter(self):
        data = self.client.get(
            "/api/products?search=keyboard"
        ).get_json()
        self.assertEqual(data["total"], 1)

    def test_combined_filters(self):
        data = self.client.get(
            "/api/products?category=Electronics&search=Mouse"
        ).get_json()
        self.assertEqual(data["total"], 1)

    def test_empty_search_results(self):
        data = self.client.get(
            "/api/products?search=nonexistent"
        ).get_json()
        self.assertEqual(data["total"], 0)

    def test_page_beyond_results(self):
        data = self.client.get(
            "/api/products?page=10"
        ).get_json()
        self.assertEqual(data["products"], [])

    def test_product_not_found(self):
        response = self.client.get("/api/products/99999")
        self.assertEqual(response.status_code, 404)
