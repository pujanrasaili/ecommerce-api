import unittest

from app import create_app
from models import db


class ApiTestCase(unittest.TestCase):

    def setUp(self):
        self.app = create_app({
            "TESTING": True,
            "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
            "SECRET_KEY": "testing-only-secret",
            "JWT_SECRET_KEY": "testing-only-jwt-secret-not-for-production"
        })

        self.addCleanup(self.cleanup_database)
        self.client = self.app.test_client()

        with self.app.app_context():
            db.create_all()

    def cleanup_database(self):
        with self.app.app_context():
            db.session.remove()
            db.engine.dispose()
