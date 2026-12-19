import unittest

from models import User
from testing_utils import ApiTestCase


class TestRegistrationSecurity(ApiTestCase):

    def register(self, **overrides):
        data = {
            "username": "testcustomer",
            "email": "customer@example.com",
            "password": "SecureTest123!"
        }
        data.update(overrides)
        return self.client.post("/api/register", json=data)

    def test_default_customer_role(self):
        response = self.register()
        self.assertEqual(response.status_code, 201)

        with self.app.app_context():
            user = User.query.filter_by(
                username="testcustomer"
            ).first()
            self.assertEqual(user.role, "customer")

    def test_registration_cannot_create_admin(self):
        response = self.register(role="admin")
        self.assertEqual(response.status_code, 201)

        with self.app.app_context():
            user = User.query.filter_by(
                username="testcustomer"
            ).first()
            self.assertEqual(user.role, "customer")

    def test_registration_ignores_unknown_role(self):
        response = self.register(role="superadmin")
        self.assertEqual(response.status_code, 201)

        with self.app.app_context():
            user = User.query.filter_by(
                username="testcustomer"
            ).first()
            self.assertEqual(user.role, "customer")

    def test_customer_cannot_create_product(self):
        self.assertEqual(
            self.register(role="admin").status_code, 201
        )

        login = self.client.post("/api/login", json={
            "username": "testcustomer",
            "password": "SecureTest123!"
        })
        self.assertEqual(login.status_code, 200)

        token = login.get_json()["token"]

        response = self.client.post(
            "/api/products",
            json={"name": "Test Product", "price": 100},
            headers={"Authorization": f"Bearer {token}"}
        )
        self.assertEqual(response.status_code, 403)

    def test_password_is_not_stored_as_plaintext(self):
        self.assertEqual(self.register().status_code, 201)

        with self.app.app_context():
            user = User.query.filter_by(
                username="testcustomer"
            ).first()
            self.assertNotEqual(user.password, "SecureTest123!")


if __name__ == "__main__":
    unittest.main()
