"""Windows DPAPI helpers for protecting local licensing credentials.

Credentials are encrypted for the current Windows user. This module does
not write plaintext credentials to disk.
"""
from __future__ import annotations

import ctypes
import os
from ctypes import wintypes


class SecureStorageError(Exception):
    """Raised when Windows credential protection fails."""


class _DataBlob(ctypes.Structure):
    _fields_ = [
        ("cbData", wintypes.DWORD),
        ("pbData", ctypes.POINTER(ctypes.c_byte)),
    ]


_CRYPTPROTECT_UI_FORBIDDEN = 0x01


def _windows_api():
    if os.name != "nt":
        raise SecureStorageError("DPAPI storage is available only on Windows")

    crypt32 = ctypes.WinDLL("crypt32", use_last_error=True)
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)

    crypt32.CryptProtectData.argtypes = [
        ctypes.POINTER(_DataBlob),
        wintypes.LPCWSTR,
        ctypes.POINTER(_DataBlob),
        ctypes.c_void_p,
        ctypes.c_void_p,
        wintypes.DWORD,
        ctypes.POINTER(_DataBlob),
    ]
    crypt32.CryptProtectData.restype = wintypes.BOOL

    crypt32.CryptUnprotectData.argtypes = [
        ctypes.POINTER(_DataBlob),
        ctypes.POINTER(wintypes.LPWSTR),
        ctypes.POINTER(_DataBlob),
        ctypes.c_void_p,
        ctypes.c_void_p,
        wintypes.DWORD,
        ctypes.POINTER(_DataBlob),
    ]
    crypt32.CryptUnprotectData.restype = wintypes.BOOL

    kernel32.LocalFree.argtypes = [ctypes.c_void_p]
    kernel32.LocalFree.restype = ctypes.c_void_p

    return crypt32, kernel32


def _input_blob(data: bytes):
    if not isinstance(data, bytes):
        raise TypeError("Credential data must be bytes")
    if not data:
        raise ValueError("Credential data cannot be empty")

    buffer = ctypes.create_string_buffer(data)
    blob = _DataBlob(
        len(data),
        ctypes.cast(buffer, ctypes.POINTER(ctypes.c_byte)),
    )
    return blob, buffer


def protect_bytes(data: bytes) -> bytes:
    """Encrypt bytes using DPAPI for the current Windows user."""
    crypt32, kernel32 = _windows_api()
    source, source_buffer = _input_blob(data)
    output = _DataBlob()

    success = crypt32.CryptProtectData(
        ctypes.byref(source),
        "Maya AI licensing credential",
        None,
        None,
        None,
        _CRYPTPROTECT_UI_FORBIDDEN,
        ctypes.byref(output),
    )

    if not success:
        raise SecureStorageError(
            f"Windows credential encryption failed: {ctypes.get_last_error()}"
        )

    try:
        return ctypes.string_at(output.pbData, output.cbData)
    finally:
        kernel32.LocalFree(output.pbData)


def unprotect_bytes(encrypted: bytes) -> bytes:
    """Decrypt a DPAPI blob for the current Windows user."""
    crypt32, kernel32 = _windows_api()
    source, source_buffer = _input_blob(encrypted)
    output = _DataBlob()
    description = wintypes.LPWSTR()

    success = crypt32.CryptUnprotectData(
        ctypes.byref(source),
        ctypes.byref(description),
        None,
        None,
        None,
        _CRYPTPROTECT_UI_FORBIDDEN,
        ctypes.byref(output),
    )

    if not success:
        raise SecureStorageError(
            f"Windows credential decryption failed: {ctypes.get_last_error()}"
        )

    try:
        return ctypes.string_at(output.pbData, output.cbData)
    finally:
        kernel32.LocalFree(output.pbData)
        if description:
            kernel32.LocalFree(description)

# Persistent credential storage

import json
import tempfile
from pathlib import Path
from typing import Any


def default_storage_path() -> Path:
    """Return the current user's Maya licensing credential path."""
    base = os.environ.get("LOCALAPPDATA")
    if not base:
        raise SecureStorageError("Windows user data directory unavailable")
    return Path(base) / "MayaAI" / "licensing" / "credential.dat"


def save_credential(
    credential: dict[str, Any],
    path: str | Path | None = None,
) -> None:
    """Encrypt and atomically save a credential dictionary."""
    if not isinstance(credential, dict) or not credential:
        raise ValueError("Credential must be a non-empty dictionary")

    try:
        plaintext = json.dumps(
            credential,
            ensure_ascii=False,
            separators=(",", ":"),
        ).encode("utf-8")
    except (TypeError, ValueError) as exc:
        raise ValueError("Credential contains unsupported values") from exc

    encrypted = protect_bytes(plaintext)
    destination = Path(path) if path is not None else default_storage_path()

    try:
        destination.parent.mkdir(parents=True, exist_ok=True)

        temp_name = None
        try:
            with tempfile.NamedTemporaryFile(
                mode="wb",
                dir=str(destination.parent),
                prefix=".maya-credential-",
                suffix=".tmp",
                delete=False,
            ) as temporary:
                temp_name = temporary.name
                temporary.write(encrypted)
                temporary.flush()
                os.fsync(temporary.fileno())

            os.replace(temp_name, destination)
        finally:
            if temp_name and os.path.exists(temp_name):
                os.unlink(temp_name)

    except OSError as exc:
        raise SecureStorageError("Could not save encrypted credential") from exc


def load_credential(
    path: str | Path | None = None,
) -> dict[str, Any] | None:
    """Load and decrypt a saved credential; return None if absent."""
    source = Path(path) if path is not None else default_storage_path()

    try:
        encrypted = source.read_bytes()
    except FileNotFoundError:
        return None
    except OSError as exc:
        raise SecureStorageError("Could not read credential storage") from exc

    try:
        plaintext = unprotect_bytes(encrypted)
        credential = json.loads(plaintext.decode("utf-8"))
    except (SecureStorageError, UnicodeDecodeError, json.JSONDecodeError, ValueError) as exc:
        raise SecureStorageError("Stored credential is invalid") from exc

    if not isinstance(credential, dict):
        raise SecureStorageError("Stored credential has an invalid structure")

    return credential


def delete_credential(path: str | Path | None = None) -> bool:
    """Delete the saved credential; return False if it does not exist."""
    target = Path(path) if path is not None else default_storage_path()

    try:
        target.unlink()
        return True
    except FileNotFoundError:
        return False
    except OSError as exc:
        raise SecureStorageError("Could not delete credential storage") from exc
