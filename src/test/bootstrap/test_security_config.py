"""JWT API authentication and SECRET_KEY configuration."""

import importlib
import os
import unittest
from unittest.mock import patch

import config
from config import ProductionConfig
from bootstrap.app import create_app
from shared.database import db


class StatelessApiAuthenticationTest(unittest.TestCase):
    def setUp(self):
        self.app = create_app("testing")
        self.app.config.update(SECRET_KEY="testing-secret-key-of-at-least-32-bytes", WTF_CSRF_ENABLED=True)
        with self.app.app_context():
            db.create_all()
        self.client = self.app.test_client()

    def tearDown(self):
        with self.app.app_context():
            db.session.remove()
            db.drop_all()

    def test_api_post_requires_csrf_token(self):
        response = self.client.post("/auth/login", json={"email": "a@b.com", "password": "x"})
        self.assertEqual(400, response.status_code)

    def test_api_post_with_csrf_token_reaches_the_route(self):
        token = self.client.get("/auth/csrf-token").get_json()["csrf_token"]
        response = self.client.post(
            "/auth/login",
            json={"email": "a@b.com", "password": "x"},
            headers={"X-CSRFToken": token},
        )
        self.assertEqual(401, response.status_code)
        self.assertEqual({"error": "Credenciales inválidas"}, response.get_json())

    def test_protected_route_requires_a_bearer_token(self):
        response = self.client.get("/perfil/me")
        self.assertEqual(401, response.status_code)

    def test_api_exposes_a_csrf_token_for_state_changing_requests(self):
        response = self.client.get("/auth/csrf-token")
        self.assertEqual(200, response.status_code)
        self.assertTrue(response.get_json()["csrf_token"])

    def test_get_does_not_require_a_token(self):
        self.assertEqual(200, self.client.get("/convocatorias").status_code)


class SecretKeyTest(unittest.TestCase):
    def test_production_without_secret_key_fails(self):
        with patch.object(ProductionConfig, "SECRET_KEY", None):
            with self.assertRaisesRegex(RuntimeError, "SECRET_KEY"):
                create_app("production")

    def test_development_without_secret_key_generates_a_random_one(self):
        entorno = {k: v for k, v in os.environ.items() if k != "SECRET_KEY"}
        try:
            with patch.dict(os.environ, entorno, clear=True), patch("dotenv.load_dotenv"):
                first_result = importlib.reload(config).DevelopmentConfig.SECRET_KEY
                second_result = importlib.reload(config).DevelopmentConfig.SECRET_KEY
                self.assertIsNone(config.ProductionConfig.SECRET_KEY)
        finally:
            importlib.reload(config)
        self.assertEqual(64, len(first_result))
        self.assertNotEqual(first_result, second_result)


if __name__ == "__main__":
    unittest.main()
