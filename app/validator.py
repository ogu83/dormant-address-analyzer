from __future__ import annotations

import hashlib

BASE58_ALPHABET = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"


def b58decode(value: str) -> bytes:
    num = 0
    for char in value:
        if char not in BASE58_ALPHABET:
            raise ValueError(f"Invalid Base58 character: {char!r}")
        num = num * 58 + BASE58_ALPHABET.index(char)

    combined = num.to_bytes((num.bit_length() + 7) // 8, byteorder="big") if num > 0 else b""

    leading_zeros = 0
    for char in value:
        if char == "1":
            leading_zeros += 1
        else:
            break

    return b"\x00" * leading_zeros + combined


def validate_address(address: str) -> tuple[bool, str | None]:
    """Validate a legacy Base58Check Bitcoin address (prefix 1 or 3).

    Returns (True, None) on success or (False, reason) on failure.
    Bech32 addresses (bc1…) are explicitly unsupported in v1.
    """
    if not address or not address.strip():
        return False, "Address is empty"

    address = address.strip()

    if address.startswith("bc1"):
        return False, "Bech32 addresses are not supported in v1"

    if address[0] not in {"1", "3"}:
        return False, f"Unsupported address prefix: {address[0]!r}"

    if len(address) < 25 or len(address) > 34:
        return False, "Address length out of expected range (25-34 characters)"

    try:
        decoded = b58decode(address)
    except ValueError as exc:
        return False, str(exc)

    if len(decoded) != 25:
        return False, f"Invalid decoded length: expected 25 bytes, got {len(decoded)}"

    payload, checksum = decoded[:-4], decoded[-4:]
    expected = hashlib.sha256(hashlib.sha256(payload).digest()).digest()[:4]

    if checksum != expected:
        return False, "Checksum mismatch — address may be corrupted"

    return True, None
