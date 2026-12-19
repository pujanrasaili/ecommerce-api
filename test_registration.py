import unittest

from models import User
from testing_utils import ApiTestCase


class TestRegistrationValidation(ApiTestCase):

    def register(self, **overrides):
        data = {
            "username": "customer123",
            "email": "customer@example.com",
            "password": "SecurePassword123!"
        }
        data.update(overrides)
        return self.client.post("/api/register", json=data)

    def test_missing_json(self):
        response = self.client.post("/api/register")
        self.assertEqual(response.status_code, 400)

    def test_invalid_json(self):
        response = self.client.post(
            "/api/register",
            data="{invalid",
            content_type="application/json"
        )
        self.assertEqual(response.status_code, 400)

    def test_json_array_rejected(self):
        response = self.client.post("/api/register", json=["invalid"])
        self.assertEqual(response.status_code, 400)

    def test_invalid_username_type(self):
        self.assertEqual(self.register(username=123).status_code, 400)

    def test_blank_username(self):
        self.assertEqual(self.register(username="   ").status_code, 400)

    def test_short_username(self):
        self.assertEqual(self.register(username="ab").status_code, 400)

    def test_long_username(self):
        self.assertEqual(self.register(username="a" * 81).status_code, 400)

    def test_invalid_email(self):
        self.assertEqual(self.register(email="invalid-email").status_code, 400)

    def test_invalid_email_type(self):
        self.assertEqual(self.register(email=123).status_code, 400)

    def test_short_password(self):
        self.assertEqual(self.register(password="123").status_code, 400)

    def test_long_password(self):
        self.assertEqual(self.register(password="a" * 129).status_code, 400)

    def test_invalid_password_type(self):
        self.assertEqual(self.register(password=123).status_code, 400)

    def test_registration_normalizes_fields(self):
        response = self.register(
            username="  customer123  ",
            email="  CUSTOMER@EXAMPLE.COM  "
        )
        self.assertEqual(response.status_code, 201)

        with self.app.app_context():
            user = User.query.filter_by(username="customer123").first()
            self.assertIsNotNone(user)
            self.assertEqual(user.email, "customer@example.com")


if __name__ == "__main__":
    unittest.main()
