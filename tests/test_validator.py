import pytest

from app.validator import validate_address


def test_valid_legacy_1_address():
    ok, err = validate_address("1BoatSLRHtKNngkdXEeobR76b53LETtpyT")
    assert ok is True
    assert err is None


def test_valid_legacy_1_genesis_address():
    ok, err = validate_address("1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa")
    assert ok is True
    assert err is None


def test_valid_p2sh_3_address():
    ok, err = validate_address("3J98t1WpEZ73CNmQviecrnyiWrnqRhWNLy")
    assert ok is True
    assert err is None


def test_invalid_empty_string():
    ok, err = validate_address("")
    assert ok is False
    assert err is not None


def test_invalid_whitespace_only():
    ok, err = validate_address("   ")
    assert ok is False


def test_invalid_random_string():
    ok, err = validate_address("not-a-bitcoin-address")
    assert ok is False
    assert err is not None


def test_invalid_bech32_unsupported():
    ok, err = validate_address("bc1qar0srrr7xfkvy5l643lydnw9re59gtzzwf5mdq")
    assert ok is False
    assert "Bech32" in err


def test_invalid_bad_checksum():
    # Modify last character to corrupt the checksum
    ok, err = validate_address("1BoatSLRHtKNngkdXEeobR76b53LETtpyX")
    assert ok is False


def test_invalid_unsupported_prefix():
    ok, err = validate_address("2invalid")
    assert ok is False


def test_strips_whitespace():
    ok, err = validate_address("  1BoatSLRHtKNngkdXEeobR76b53LETtpyT  ")
    assert ok is True
