import unittest
from unittest.mock import patch

from sqlalchemy.exc import IntegrityError
from models import db, User
from testing_utils import ApiTestCase


class TestRegistrationIntegrity(ApiTestCase):

    def register(self, **overrides):
        data = {
            "username": "customer123",
            "email": "customer@example.com",
            "password": "SecurePassword123!"
        }
        data.update(overrides)
        return self.client.post("/api/register", json=data)

    def test_duplicate_username(self):
        self.assertEqual(self.register().status_code, 201)
        response = self.register(email="other@example.com")
        self.assertEqual(response.status_code, 400)

    def test_duplicate_email(self):
        self.assertEqual(self.register().status_code, 201)
        response = self.register(username="anothercustomer")
        self.assertEqual(response.status_code, 400)

    def test_duplicate_normalized_email(self):
        self.assertEqual(self.register().status_code, 201)
        response = self.register(
            username="anothercustomer",
            email=" CUSTOMER@EXAMPLE.COM "
        )
        self.assertEqual(response.status_code, 400)

    def test_duplicate_does_not_create_extra_account(self):
        self.assertEqual(self.register().status_code, 201)
        self.register()

        with self.app.app_context():
            self.assertEqual(User.query.count(), 1)

    def test_integrity_error_returns_conflict(self):
        error = IntegrityError("INSERT", {}, Exception("conflict"))

        with patch.object(db.session, "commit", side_effect=error):
            response = self.register()

        self.assertEqual(response.status_code, 409)

    def test_failed_registration_rolls_back(self):
        error = IntegrityError("INSERT", {}, Exception("conflict"))

        with self.app.app_context():
            with patch.object(db.session, "commit", side_effect=error):
                with patch.object(
                    db.session,
                    "rollback",
                    wraps=db.session.rollback
                ) as rollback:
                    response = self.register()
                    self.assertEqual(response.status_code, 409)
                    rollback.assert_called_once()

            self.assertEqual(User.query.count(), 0)

        self.assertEqual(self.register().status_code, 201)


if __name__ == "__main__":
    unittest.main()
