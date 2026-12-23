"""Client for the Maya License Manager activation API.

The client never prints or logs activation keys or device identifiers.
Signing keys remain server-side.
"""

from __future__ import annotations

import hashlib
import json
import math
import re
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from typing import Any


_KEY_PATTERN = re.compile(
    r"^[A-HJ-NP-Z2-9]{5}(?:-[A-HJ-NP-Z2-9]{5}){2}$"
)

_ALLOWED_ENDPOINTS = frozenset({"activate", "verify-key"})


class LicenseClientError(Exception):
    """Transport or server-response error."""


class LicenseRejected(LicenseClientError):
    """The server rejected an activation or verification request."""

    def __init__(self, reason: str):
        self.reason = reason
        super().__init__(f"License rejected: {reason}")


@dataclass(frozen=True)
class LicenseResult:
    valid: bool
    reason: str
    license_id: str | None = None
    tier: str | None = None
    expires_at: str | None = None

    @classmethod
    def from_response(cls, data: dict[str, Any]) -> "LicenseResult":
        if not isinstance(data, dict):
            raise LicenseClientError("Invalid license server response")

        if not isinstance(data.get("valid"), bool):
            raise LicenseClientError("Invalid license server response")

        reason = data.get("reason", "unknown")
        license_id = data.get("license_id")
        tier = data.get("tier")
        expires_at = data.get("expires_at")

        if not isinstance(reason, str) or not reason.strip():
            raise LicenseClientError("Invalid license server response")

        if license_id is not None and (
            not isinstance(license_id, str) or not license_id.strip()
        ):
            raise LicenseClientError("Invalid license server response")

        if tier is not None and (
            not isinstance(tier, str) or not tier.strip()
        ):
            raise LicenseClientError("Invalid license server response")

        if expires_at is not None and not isinstance(expires_at, str):
            raise LicenseClientError("Invalid license server response")

        return cls(
            valid=data["valid"],
            reason=reason,
            license_id=license_id,
            tier=tier,
            expires_at=expires_at,
        )


def normalize_activation_key(key: str) -> str:
    """Normalize and validate the grouped activation key."""

    if not isinstance(key, str):
        raise ValueError("Activation key must be text")

    normalized = key.strip().upper()

    if not _KEY_PATTERN.fullmatch(normalized):
        raise ValueError("Invalid activation key format")

    return normalized


def hash_activation_key(key: str) -> str:
    """Return the SHA-256 digest format used by the license server."""

    normalized = normalize_activation_key(key)
    material = "maya-activation-v1:" + normalized

    return hashlib.sha256(
        material.encode("utf-8")
    ).hexdigest()


class LicenseClient:
    """HTTPS client for the activation and verification endpoints."""

    def __init__(self, server_url: str, timeout: float = 10.0):

        if not isinstance(server_url, str) or not server_url.strip():
            raise ValueError("License server URL is required")

        if isinstance(timeout, bool) or not isinstance(timeout, (int, float)):
            raise ValueError("Timeout must be a positive finite number")

        if not math.isfinite(timeout) or timeout <= 0:
            raise ValueError("Timeout must be a positive finite number")

        normalized_url = server_url.strip()
        parsed = urllib.parse.urlsplit(normalized_url)

        local_hosts = {"localhost", "127.0.0.1", "::1"}

        if parsed.scheme != "https" and not (
            parsed.scheme == "http" and parsed.hostname in local_hosts
        ):
            raise ValueError("License server must use HTTPS")

        if not parsed.hostname:
            raise ValueError("Invalid license server URL")

        if parsed.username is not None or parsed.password is not None:
            raise ValueError("Credentials are not allowed in server URL")

        if parsed.query or parsed.fragment:
            raise ValueError("Query and fragment are not allowed in server URL")

        if parsed.port is not None and not (1 <= parsed.port <= 65535):
            raise ValueError("Invalid license server port")

        if parsed.hostname not in local_hosts and parsed.scheme != "https":
            raise ValueError("Remote license server must use HTTPS")

        if parsed.path and parsed.path != "/":
            raise ValueError("Server URL must not contain an API path")

        self.server_url = normalized_url.rstrip("/")
        self.timeout = float(timeout)

    def _post(
        self,
        endpoint: str,
        activation_key: str,
        device_id: str,
    ) -> LicenseResult:

        if endpoint not in _ALLOWED_ENDPOINTS:
            raise ValueError("Unsupported license endpoint")

        key = normalize_activation_key(activation_key)

        if not isinstance(device_id, str) or not device_id.strip():
            raise ValueError("Device identifier is required")

        if len(device_id) > 512:
            raise ValueError("Device identifier is too long")

        body = json.dumps({
            "activation_key": key,
            "device_id": device_id.strip(),
        }).encode("utf-8")

        request = urllib.request.Request(
            f"{self.server_url}/{endpoint}",
            data=body,
            headers={"Content-Type": "application/json"},
            method="POST",
        )

        try:
            with urllib.request.urlopen(
                request,
                timeout=self.timeout,
            ) as response:
                data = json.loads(response.read().decode("utf-8"))

        except urllib.error.HTTPError as exc:
            raise LicenseClientError(
                f"License server HTTP error: {exc.code}"
            ) from exc

        except (
            urllib.error.URLError,
            TimeoutError,
            OSError,
        ) as exc:
            raise LicenseClientError(
                "Could not connect to the license server"
            ) from exc

        except (
            UnicodeDecodeError,
            json.JSONDecodeError,
        ) as exc:
            raise LicenseClientError(
                "License server returned invalid data"
            ) from exc

        if not isinstance(data, dict):
            raise LicenseClientError(
                "Invalid license server response"
            )

        result = LicenseResult.from_response(data)

        if not result.valid:
            raise LicenseRejected(result.reason)

        return result

    def activate(
        self,
        activation_key: str,
        device_id: str,
    ) -> LicenseResult:
        """Activate a key and bind it to its first device."""

        return self._post(
            "activate",
            activation_key,
            device_id,
        )

    def verify(
        self,
        activation_key: str,
        device_id: str,
    ) -> LicenseResult:
        """Verify an activated key on its bound device."""

        return self._post(
            "verify-key",
            activation_key,
            device_id,
        )