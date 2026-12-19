import unittest

from testing_utils import ApiTestCase


class TestLoginValidation(ApiTestCase):

    def setUp(self):
        super().setUp()
        response = self.client.post("/api/register", json={
            "username": "customer123",
            "email": "customer@example.com",
            "password": "SecurePassword123!"
        })
        self.assertEqual(response.status_code, 201)

    def login(self, **overrides):
        data = {
            "username": "customer123",
            "password": "SecurePassword123!"
        }
        data.update(overrides)
        return self.client.post("/api/login", json=data)

    def test_valid_login(self):
        response = self.login()
        self.assertEqual(response.status_code, 200)
        self.assertIn("token", response.get_json())

    def test_wrong_password(self):
        self.assertEqual(self.login(password="wrong").status_code, 401)

    def test_unknown_username(self):
        self.assertEqual(self.login(username="unknown").status_code, 401)

    def test_invalid_username_type(self):
        self.assertEqual(self.login(username=123).status_code, 400)

    def test_invalid_password_type(self):
        self.assertEqual(self.login(password=123).status_code, 400)

    def test_blank_username(self):
        self.assertEqual(self.login(username=" ").status_code, 400)

    def test_blank_password(self):
        self.assertEqual(self.login(password=" ").status_code, 400)

    def test_missing_json(self):
        self.assertEqual(self.client.post("/api/login").status_code, 400)

    def test_json_array(self):
        response = self.client.post("/api/login", json=["invalid"])
        self.assertEqual(response.status_code, 400)

    def test_oversized_password(self):
        self.assertEqual(self.login(password="a" * 129).status_code, 400)

    def test_username_whitespace(self):
        self.assertEqual(self.login(username=" customer123 ").status_code, 200)

    def test_password_hash_not_exposed(self):
        response = self.login()
        self.assertEqual(response.status_code, 200)
        self.assertNotIn("password", response.get_json()["user"])


if __name__ == "__main__":
    unittest.main()
