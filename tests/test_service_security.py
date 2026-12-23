import unittest

from unittest.mock import Mock, patch

from maya.licensing.activation import (
    LicenseResult,
    LicenseClientError,
)

from maya.licensing.service import LicensingService


class LicensingServiceSecurityTests(unittest.TestCase):

    def setUp(self):
        self.client = Mock()
        self.service = LicensingService(
            client=self.client,
            storage_path="test-credential.dat",
        )

    def valid_result(self):
        return LicenseResult(
            valid=True,
            reason="valid",
            license_id="TEST-LICENSE",
            tier="pro",
            expires_at=None,
        )

    def test_empty_device_id_rejected_before_server_call(self):
        with self.assertRaises(ValueError):
            self.service.activate(
                "ABCDE-FGHJK-LMNPQ",
                "",
            )

        self.client.activate.assert_not_called()

    def test_invalid_key_rejected_before_server_call(self):
        with self.assertRaises(ValueError):
            self.service.activate(
                "INVALID-KEY",
                "device-123",
            )

        self.client.activate.assert_not_called()

    @patch("maya.licensing.service.save_credential")
    def test_storage_failure_is_propagated(self, save_mock):
        self.client.activate.return_value = self.valid_result()
        save_mock.side_effect = OSError("Storage unavailable")

        with self.assertRaises(OSError):
            self.service.activate(
                "ABCDE-FGHJK-LMNPQ",
                "device-123",
            )

    @patch("maya.licensing.service.load_credential")
    def test_corrupt_credential_rejected(self, load_mock):
        load_mock.return_value = ["invalid"]

        with self.assertRaises(LicenseClientError):
            self.service.verify_saved()

        self.client.verify.assert_not_called()

    @patch("maya.licensing.service.load_credential")
    def test_boolean_storage_version_rejected(self, load_mock):
        load_mock.return_value = {
            "version": True,
            "activation_key": "ABCDE-FGHJK-LMNPQ",
            "device_id": "device-123",
        }

        with self.assertRaises(LicenseClientError):
            self.service.verify_saved()

        self.client.verify.assert_not_called()

    @patch("maya.licensing.service.load_credential")
    def test_unknown_storage_version_rejected(self, load_mock):
        load_mock.return_value = {
            "version": 99,
            "activation_key": "ABCDE-FGHJK-LMNPQ",
            "device_id": "device-123",
        }

        with self.assertRaises(LicenseClientError):
            self.service.verify_saved()

        self.client.verify.assert_not_called()

    @patch("maya.licensing.service.load_credential")
    def test_invalid_saved_activation_key_rejected(self, load_mock):
        load_mock.return_value = {
            "version": 1,
            "activation_key": "INVALID",
            "device_id": "device-123",
        }

        with self.assertRaises(LicenseClientError):
            self.service.verify_saved()

        self.client.verify.assert_not_called()

    @patch("maya.licensing.service.load_credential")
    def test_empty_saved_device_id_rejected(self, load_mock):
        load_mock.return_value = {
            "version": 1,
            "activation_key": "ABCDE-FGHJK-LMNPQ",
            "device_id": " ",
        }

        with self.assertRaises(LicenseClientError):
            self.service.verify_saved()

        self.client.verify.assert_not_called()

    @patch("maya.licensing.service.load_credential")
    def test_invalid_saved_license_id_rejected(self, load_mock):
        load_mock.return_value = {
            "version": 1,
            "activation_key": "ABCDE-FGHJK-LMNPQ",
            "device_id": "device-123",
            "license_id": 123,
        }

        with self.assertRaises(LicenseClientError):
            self.service.verify_saved()

        self.client.verify.assert_not_called()

    @patch("maya.licensing.service.load_credential")
    def test_successful_saved_verification(self, load_mock):
        load_mock.return_value = {
            "version": 1,
            "activation_key": "ABCDE-FGHJK-LMNPQ",
            "device_id": "device-123",
            "license_id": "TEST-LICENSE",
        }

        self.client.verify.return_value = self.valid_result()

        result = self.service.verify_saved()

        self.assertTrue(result.valid)
        self.client.verify.assert_called_once_with(
            "ABCDE-FGHJK-LMNPQ",
            "device-123",
        )

    @patch("maya.licensing.service.load_credential")
    def test_invalid_server_result_rejected(self, load_mock):
        load_mock.return_value = {
            "version": 1,
            "activation_key": "ABCDE-FGHJK-LMNPQ",
            "device_id": "device-123",
        }

        self.client.verify.return_value = {
            "valid": True,
        }

        with self.assertRaises(LicenseClientError):
            self.service.verify_saved()

    @patch("maya.licensing.service.delete_credential")
    def test_logout_deletes_local_credential(self, delete_mock):
        delete_mock.return_value = True

        self.assertTrue(self.service.logout())
        delete_mock.assert_called_once_with("test-credential.dat")


if __name__ == "__main__":
    unittest.main()