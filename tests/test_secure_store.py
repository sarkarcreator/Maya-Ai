import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from maya.licensing import secure_store


class SecureStoreTests(unittest.TestCase):

    def test_input_blob_rejects_non_bytes(self):
        with self.assertRaises(TypeError):
            secure_store._input_blob("not bytes")

    def test_input_blob_rejects_empty_bytes(self):
        with self.assertRaises(ValueError):
            secure_store._input_blob(b"")

    def test_non_windows_api_rejected(self):
        with patch.object(secure_store.os, "name", "posix"):
            with self.assertRaises(secure_store.SecureStorageError):
                secure_store._windows_api()

    def test_missing_credential_returns_none(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "missing.dat"
            self.assertIsNone(secure_store.load_credential(path))

    def test_corrupt_encrypted_data_raises_storage_error(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "credential.dat"
            path.write_bytes(b"invalid-dpapi-data")

            with patch.object(
                secure_store,
                "unprotect_bytes",
                side_effect=secure_store.SecureStorageError("decrypt failed"),
            ):
                with self.assertRaises(secure_store.SecureStorageError):
                    secure_store.load_credential(path)

    def test_invalid_json_raises_storage_error(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "credential.dat"
            path.write_bytes(b"encrypted-placeholder")

            with patch.object(
                secure_store,
                "unprotect_bytes",
                return_value=b"{invalid-json",
            ):
                with self.assertRaises(secure_store.SecureStorageError):
                    secure_store.load_credential(path)

    def test_non_dictionary_credential_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "credential.dat"
            path.write_bytes(b"encrypted-placeholder")

            with patch.object(
                secure_store,
                "unprotect_bytes",
                return_value=json.dumps(["not", "a", "dict"]).encode("utf-8"),
            ):
                with self.assertRaises(secure_store.SecureStorageError):
                    secure_store.load_credential(path)

    def test_empty_credential_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "credential.dat"
            with self.assertRaises(ValueError):
                secure_store.save_credential({}, path)

    def test_delete_missing_credential_returns_false(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "missing.dat"
            self.assertFalse(secure_store.delete_credential(path))

    def test_delete_existing_credential_returns_true(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "credential.dat"
            path.write_bytes(b"placeholder")

            self.assertTrue(secure_store.delete_credential(path))
            self.assertFalse(path.exists())



    def test_encryption_failure_does_not_write_credential(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "credential.dat"

            with patch.object(
                secure_store,
                "protect_bytes",
                side_effect=secure_store.SecureStorageError("encryption failed"),
            ):
                with self.assertRaises(secure_store.SecureStorageError):
                    secure_store.save_credential(
                        {"activation_key": "ABCDE-FGHJK-LMNPQ"},
                        path,
                    )

            self.assertFalse(path.exists())
            self.assertEqual(list(Path(folder).iterdir()), [])



    def test_dpapi_decryption_failure_is_wrapped(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "credential.dat"
            path.write_bytes(b"corrupted-encrypted-data")

            with patch.object(
                secure_store,
                "unprotect_bytes",
                side_effect=secure_store.SecureStorageError("DPAPI failed"),
            ):
                with self.assertRaisesRegex(
                    secure_store.SecureStorageError,
                    "Stored credential is invalid",
                ):
                    secure_store.load_credential(path)


if __name__ == "__main__":
    unittest.main()
