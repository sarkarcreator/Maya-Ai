import unittest

from unittest.mock import patch

from maya.licensing.activation import (
    LicenseClient,
    LicenseClientError,
    LicenseResult,
)


class ActivationSecurityTests(unittest.TestCase):

    def test_remote_http_server_rejected(self):
        with self.assertRaises(ValueError):
            LicenseClient("http://example.com")

    def test_url_with_username_rejected(self):
        with self.assertRaises(ValueError):
            LicenseClient("https://user@example.com")

    def test_url_with_password_rejected(self):
        with self.assertRaises(ValueError):
            LicenseClient("https://user:password@example.com")

    def test_url_with_query_rejected(self):
        with self.assertRaises(ValueError):
            LicenseClient("https://example.com?token=test")

    def test_url_with_fragment_rejected(self):
        with self.assertRaises(ValueError):
            LicenseClient("https://example.com#section")

    def test_url_with_api_path_rejected(self):
        with self.assertRaises(ValueError):
            LicenseClient("https://example.com/api")

    def test_non_finite_timeout_rejected(self):
        with self.assertRaises(ValueError):
            LicenseClient("https://example.com", timeout=float("inf"))

        with self.assertRaises(ValueError):
            LicenseClient("https://example.com", timeout=float("nan"))

    def test_zero_timeout_rejected(self):
        with self.assertRaises(ValueError):
            LicenseClient("https://example.com", timeout=0)

    def test_boolean_timeout_rejected(self):
        with self.assertRaises(ValueError):
            LicenseClient("https://example.com", timeout=True)

    def test_invalid_license_id_type_rejected(self):
        with self.assertRaises(LicenseClientError):
            LicenseResult.from_response({
                "valid": True,
                "reason": "valid",
                "license_id": 123,
                "tier": "pro",
            })

    def test_invalid_tier_type_rejected(self):
        with self.assertRaises(LicenseClientError):
            LicenseResult.from_response({
                "valid": True,
                "reason": "valid",
                "license_id": "TEST-LICENSE",
                "tier": ["pro"],
            })

    def test_invalid_expiry_type_rejected(self):
        with self.assertRaises(LicenseClientError):
            LicenseResult.from_response({
                "valid": True,
                "reason": "valid",
                "license_id": "TEST-LICENSE",
                "tier": "pro",
                "expires_at": 12345,
            })

    def test_empty_reason_rejected(self):
        with self.assertRaises(LicenseClientError):
            LicenseResult.from_response({
                "valid": True,
                "reason": "",
                "license_id": "TEST-LICENSE",
                "tier": "pro",
            })

    def test_unsupported_endpoint_rejected(self):
        client = LicenseClient("https://example.com")

        with self.assertRaises(ValueError):
            client._post("unknown-endpoint", "ABCDE-FGHIJ-KLMNP", "device-1")

    def test_localhost_http_allowed(self):
        client = LicenseClient("http://localhost:8000")
        self.assertEqual(client.server_url, "http://localhost:8000")


if __name__ == "__main__":
    unittest.main()