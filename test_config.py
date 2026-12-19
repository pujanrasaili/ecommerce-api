import os
import unittest
import subprocess
import sys
from datetime import timedelta

from config import Config


class TestConfiguration(unittest.TestCase):

    def test_application_secret_exists(self):
        self.assertTrue(Config.SECRET_KEY)

    def test_jwt_secret_exists(self):
        self.assertTrue(Config.JWT_SECRET_KEY)

    def test_track_modifications_disabled(self):
        self.assertFalse(Config.SQLALCHEMY_TRACK_MODIFICATIONS)

    def test_token_expiration(self):
        self.assertEqual(
            Config.JWT_ACCESS_TOKEN_EXPIRES,
            timedelta(hours=1)
        )

    def test_environment_configuration(self):
        env = os.environ.copy()
        env.update({
            "SECRET_KEY": "test-application-secret",
            "JWT_SECRET_KEY": "test-jwt-secret",
            "DATABASE_URL": "sqlite:///:memory:"
        })

        subprocess.run(
            [
                sys.executable, "-B", "-c",
                "from config import Config; "
                "assert Config.SECRET_KEY == 'test-application-secret'; "
                "assert Config.JWT_SECRET_KEY == 'test-jwt-secret'; "
                "assert Config.SQLALCHEMY_DATABASE_URI == 'sqlite:///:memory:'"
            ],
            env=env,
            check=True
        )

    def test_generated_secrets(self):
        env = os.environ.copy()
        env.pop("SECRET_KEY", None)
        env.pop("JWT_SECRET_KEY", None)

        subprocess.run(
            [
                sys.executable, "-B", "-c",
                "from config import Config; "
                "assert len(Config.SECRET_KEY) == 64; "
                "assert len(Config.JWT_SECRET_KEY) == 64; "
                "assert Config.SECRET_KEY != Config.JWT_SECRET_KEY"
            ],
            env=env,
            check=True
        )
