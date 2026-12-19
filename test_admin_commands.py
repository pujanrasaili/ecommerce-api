import unittest

from models import User
from testing_utils import ApiTestCase
from werkzeug.security import check_password_hash


class TestAdminCommands(ApiTestCase):

    def create_admin(self, username="administrator",
                     email="admin@example.com",
                     password="SecureAdmin123!"):
        runner = self.app.test_cli_runner()

        return runner.invoke(args=[
            "create-admin",
            "--username", username,
            "--email", email,
            "--password", password
        ])

    def test_create_admin(self):
        result = self.create_admin()
        self.assertEqual(result.exit_code, 0, result.output)

        with self.app.app_context():
            user = User.query.filter_by(username="administrator").first()
            self.assertIsNotNone(user)
            self.assertEqual(user.role, "admin")
            self.assertTrue(
                check_password_hash(user.password, "SecureAdmin123!")
            )

    def test_duplicate_admin_username(self):
        self.assertEqual(self.create_admin().exit_code, 0)
        result = self.create_admin(email="other@example.com")
        self.assertNotEqual(result.exit_code, 0)

    def test_duplicate_admin_email(self):
        self.assertEqual(self.create_admin().exit_code, 0)
        result = self.create_admin(username="anotheradmin")
        self.assertNotEqual(result.exit_code, 0)

    def test_invalid_admin_password(self):
        result = self.create_admin(password="123")
        self.assertNotEqual(result.exit_code, 0)

    def test_invalid_admin_username(self):
        result = self.create_admin(username="a")
        self.assertNotEqual(result.exit_code, 0)

    def test_invalid_admin_email(self):
        result = self.create_admin(email="invalid")
        self.assertNotEqual(result.exit_code, 0)

    def test_admin_can_create_product(self):
        self.assertEqual(self.create_admin().exit_code, 0)

        login = self.client.post("/api/login", json={
            "username": "administrator",
            "password": "SecureAdmin123!"
        })

        self.assertEqual(login.status_code, 200)
        token = login.get_json()["token"]

        response = self.client.post(
            "/api/products",
            json={"name": "Keyboard", "price": 50, "stock": 10},
            headers={"Authorization": f"Bearer {token}"}
        )

        self.assertEqual(response.status_code, 201)


if __name__ == "__main__":
    unittest.main()
