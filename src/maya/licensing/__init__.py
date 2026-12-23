"""Maya AI licensing package."""

from .activation import (
    LicenseClient,
    LicenseResult,
    LicenseClientError,
    LicenseRejected,
)

from .service import LicensingService

from .secure_store import (
    SecureStorageError,
    save_credential,
    load_credential,
    delete_credential,
)

from .entitlements import (
    Entitlement,
    resolve_entitlement,
)

__all__ = [
    "LicenseClient",
    "LicenseResult",
    "LicenseClientError",
    "LicenseRejected",
    "LicensingService",
    "SecureStorageError",
    "save_credential",
    "load_credential",
    "delete_credential",
    "Entitlement",
    "resolve_entitlement",
]