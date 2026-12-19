from testing_utils import ApiTestCase


class TestAuthenticationRateLimits(ApiTestCase):

    def login(self):
        return self.client.post(
            "/api/login",
            json={
                "username": "unknown",
                "password": "invalid-password"
            }
        )

    def register(self):
        return self.client.post(
            "/api/register",
            json={}
        )

    def test_login_allowed_before_limit(self):
        for _ in range(10):
            self.assertEqual(self.login().status_code, 401)

    def test_login_rate_limit(self):
        for _ in range(10):
            self.login()

        self.assertEqual(self.login().status_code, 429)

    def test_registration_allowed_before_limit(self):
        for _ in range(5):
            self.assertEqual(self.register().status_code, 400)

    def test_registration_rate_limit(self):
        for _ in range(5):
            self.register()

        self.assertEqual(self.register().status_code, 429)

    def test_rate_limit_returns_json(self):
        for _ in range(10):
            self.login()

        response = self.login()
        self.assertEqual(response.status_code, 429)
        self.assertTrue(response.is_json)

    def test_independent_endpoint_limits(self):
        for _ in range(10):
            self.login()

        self.assertEqual(self.login().status_code, 429)
        self.assertEqual(self.register().status_code, 400)

    def test_public_catalogue_remains_available(self):
        for _ in range(10):
            self.login()

        self.assertEqual(self.login().status_code, 429)
        self.assertEqual(
            self.client.get("/api/products").status_code, 200
        )
