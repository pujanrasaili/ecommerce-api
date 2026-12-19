from testing_utils import ApiTestCase


class TestErrorResponses(ApiTestCase):

    def test_unknown_route_returns_json(self):
        response = self.client.get("/api/unknown")
        self.assertEqual(response.status_code, 404)
        self.assertTrue(response.is_json)

    def test_missing_product_returns_json(self):
        response = self.client.get("/api/products/999999")
        self.assertEqual(response.status_code, 404)
        self.assertTrue(response.is_json)

    def test_error_contains_status(self):
        response = self.client.get("/api/unknown")
        self.assertEqual(response.get_json()["status"], 404)

    def test_error_contains_message(self):
        response = self.client.get("/api/unknown")
        self.assertIn("message", response.get_json())

    def test_method_not_allowed_returns_json(self):
        response = self.client.patch("/api/products")
        self.assertEqual(response.status_code, 405)
        self.assertTrue(response.is_json)

    def test_method_not_allowed_preserves_allow_header(self):
        response = self.client.patch("/api/products")
        self.assertIn("GET", response.headers["Allow"])

    def test_error_contains_name(self):
        response = self.client.get("/api/unknown")
        self.assertEqual(response.get_json()["error"], "Not Found")

    def test_internal_error_hides_sensitive_details(self):
        with self.app.app_context():
            handler = self.app.error_handler_spec[None][500]
            from werkzeug.exceptions import InternalServerError
            response, status = handler[InternalServerError](
                InternalServerError("Sensitive database information")
            )

            self.assertEqual(status, 500)
            self.assertNotIn(
                "Sensitive database information",
                response.get_data(as_text=True)
            )
