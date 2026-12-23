import json
import unittest
from unittest.mock import patch

from maya.licensing.activation import (
    LicenseClient,
    LicenseClientError,
    LicenseRejected,
)


class FakeResponse:
    def __init__(self, data):
        self.data = json.dumps(data).encode("utf-8")

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def read(self):
        return self.data


class LicenseClientTests(unittest.TestCase):
    def setUp(self):
        self.client = LicenseClient("https://license.example.com")
        self.key = "ABCDE-FGHJK-LMNPQ"
        self.device = "test-device-001"

    @patch("maya.licensing.activation.urllib.request.urlopen")
    def test_activate_endpoint_and_payload(self, mocked):
        mocked.return_value = FakeResponse({
            "valid": True,
            "reason": "valid",
            "license_id": "test-license",
            "tier": "pro",
            "expires_at": None,
        })

        result = self.client.activate(self.key, self.device)

        request = mocked.call_args.args[0]
        payload = json.loads(request.data.decode("utf-8"))

        self.assertTrue(result.valid)
        self.assertEqual(request.full_url, "https://license.example.com/activate")
        self.assertEqual(payload["activation_key"], self.key)
        self.assertEqual(payload["device_id"], self.device)

    @patch("maya.licensing.activation.urllib.request.urlopen")
    def test_verify_endpoint(self, mocked):
        mocked.return_value = FakeResponse({
            "valid": True,
            "reason": "valid",
            "tier": "basic",
        })

        result = self.client.verify(self.key, self.device)

        request = mocked.call_args.args[0]
        self.assertTrue(result.valid)
        self.assertEqual(
            request.full_url,
            "https://license.example.com/verify-key"
        )

    @patch("maya.licensing.activation.urllib.request.urlopen")
    def test_server_rejection(self, mocked):
        mocked.return_value = FakeResponse({
            "valid": False,
            "reason": "device_mismatch",
        })

        with self.assertRaises(LicenseRejected) as error:
            self.client.verify(self.key, self.device)

        self.assertEqual(error.exception.reason, "device_mismatch")

    def test_invalid_key_rejected_before_network(self):
        with patch(
            "maya.licensing.activation.urllib.request.urlopen"
        ) as mocked:
            with self.assertRaises(ValueError):
                self.client.activate("INVALID-KEY", self.device)

            mocked.assert_not_called()

    def test_http_only_remote_server_rejected(self):
        with self.assertRaises(ValueError):
            LicenseClient("http://license.example.com")


if __name__ == "__main__":
    unittest.main(verbosity=2)
