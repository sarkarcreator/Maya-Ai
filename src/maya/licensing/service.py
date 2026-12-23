"""High-level Maya licensing workflow."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from .activation import (
    LicenseClient,
    LicenseResult,
    LicenseClientError,
    normalize_activation_key,
)

from .secure_store import (
    save_credential,
    load_credential,
    delete_credential,
)


class LicensingService:
    """Coordinates activation, online verification and credential storage."""

    STORAGE_VERSION = 1

    def __init__(
        self,
        client: LicenseClient,
        storage_path: str | Path | None = None,
    ):
        if client is None:
            raise ValueError("License client is required")

        self.client = client
        self.storage_path = storage_path

    def activate(
        self,
        activation_key: str,
        device_id: str,
    ) -> LicenseResult:
        """Activate online, then save credentials securely."""

        normalized_key = normalize_activation_key(activation_key)

        if not isinstance(device_id, str) or not device_id.strip():
            raise ValueError("Device identifier is required")

        if len(device_id) > 512:
            raise ValueError("Device identifier is too long")

        normalized_device_id = device_id.strip()

        result = self.client.activate(
            normalized_key,
            normalized_device_id,
        )

        if not isinstance(result, LicenseResult) or result.valid is not True:
            raise LicenseClientError("Invalid activation result")

        credential: dict[str, Any] = {
            "version": self.STORAGE_VERSION,
            "activation_key": normalized_key,
            "device_id": normalized_device_id,
            "license_id": result.license_id,
        }

        # Activation is not considered locally complete until secure storage
        # succeeds. Storage errors are intentionally propagated to the caller.
        save_credential(credential, self.storage_path)

        return result

    def verify_saved(self) -> LicenseResult:
        """Verify saved credentials with the online license server."""

        credential = load_credential(self.storage_path)

        if credential is None:
            raise LicenseClientError("No saved license credentials")

        if not isinstance(credential, dict):
            raise LicenseClientError("Invalid saved credential data")

        version = credential.get("version")

        if (
            isinstance(version, bool)
            or not isinstance(version, int)
            or version != self.STORAGE_VERSION
        ):
            raise LicenseClientError(
                "Unsupported saved credential version"
            )

        activation_key = credential.get("activation_key")
        device_id = credential.get("device_id")
        license_id = credential.get("license_id")

        if not isinstance(activation_key, str):
            raise LicenseClientError(
                "Saved activation key is invalid"
            )

        if not isinstance(device_id, str) or not device_id.strip():
            raise LicenseClientError(
                "Saved device identifier is invalid"
            )

        if len(device_id) > 512:
            raise LicenseClientError(
                "Saved device identifier is too long"
            )

        if license_id is not None and not isinstance(license_id, str):
            raise LicenseClientError(
                "Saved license identifier is invalid"
            )

        try:
            normalized_key = normalize_activation_key(activation_key)
        except ValueError as exc:
            raise LicenseClientError(
                "Saved activation key is invalid"
            ) from exc

        result = self.client.verify(
            normalized_key,
            device_id.strip(),
        )

        if not isinstance(result, LicenseResult) or result.valid is not True:
            raise LicenseClientError("Invalid verification result")

        return result

    def logout(self) -> bool:
        """Delete local credentials; this does not revoke the server license."""

        return delete_credential(self.storage_path)