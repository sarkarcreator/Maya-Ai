import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock

from maya.licensing import (
    LicensingService,
    LicenseResult,
    LicenseClientError,
)


class LicensingServiceTests(unittest.TestCase):

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path = Path(self.temp.name) / "credential.dat"

        self.client = Mock()
        self.client.activate.return_value = LicenseResult(
            valid=True,
            reason="valid",
            license_id="TEST-LICENSE",
            tier="pro",
        )
        self.client.verify.return_value = LicenseResult(
            valid=True,
            reason="valid",
            license_id="TEST-LICENSE",
            tier="pro",
        )

        self.service = LicensingService(
            self.client,
            storage_path=self.path,
        )

    def tearDown(self):
        self.temp.cleanup()

    def test_activation_saves_credential(self):
        result = self.service.activate(
            "ABCDE-FGHJK-LMNPQ",
            "DUMMY-DEVICE",
        )

        self.assertTrue(result.valid)
        self.assertTrue(self.path.exists())
        self.client.activate.assert_called_once()

    def test_saved_credential_is_verified_online(self):
        self.service.activate(
            "ABCDE-FGHJK-LMNPQ",
            "DUMMY-DEVICE",
        )

        result = self.service.verify_saved()

        self.assertTrue(result.valid)
        self.client.verify.assert_called_once_with(
            "ABCDE-FGHJK-LMNPQ",
            "DUMMY-DEVICE",
        )

    def test_logout_deletes_credential(self):
        self.service.activate(
            "ABCDE-FGHJK-LMNPQ",
            "DUMMY-DEVICE",
        )

        self.assertTrue(self.service.logout())
        self.assertFalse(self.path.exists())

    def test_activation_rejection_does_not_save(self):
        self.client.activate.side_effect = LicenseClientError(
            "Simulated server failure"
        )

        with self.assertRaises(LicenseClientError):
            self.service.activate(
                "ABCDE-FGHJK-LMNPQ",
                "DUMMY-DEVICE",
            )

        self.assertFalse(self.path.exists())

    def test_verify_without_saved_credential(self):
        with self.assertRaises(LicenseClientError):
            self.service.verify_saved()


if __name__ == "__main__":
    unittest.main(verbosity=2)
