from datetime import datetime, timezone

import pytest

from app.analyzer import AddressAnalyzer
from app.api.mock_provider import MockProvider
from app.models import NormalizedAddressSummary

CUTOFF = datetime(2016, 3, 31, tzinfo=timezone.utc)
VALID_ADDRESS = "1BoatSLRHtKNngkdXEeobR76b53LETtpyT"


def make_analyzer(summary=None):
    return AddressAnalyzer(MockProvider(summary))


def test_invalid_address_returns_invalid_result():
    analyzer = make_analyzer()
    result = analyzer.analyze("not-a-valid-address", CUTOFF)
    assert result.is_valid is False
    assert result.dormant is None
    assert result.validation_error is not None


def test_valid_address_classified_dormant():
    analyzer = make_analyzer()  # last tx = 2014-01-01 < cutoff 2016-03-31
    result = analyzer.analyze(VALID_ADDRESS, CUTOFF)
    assert result.is_valid is True
    assert result.dormant is True


def test_valid_address_classified_active():
    future_cutoff = datetime(2010, 1, 1, tzinfo=timezone.utc)
    analyzer = make_analyzer()  # last tx = 2014 > cutoff 2010
    result = analyzer.analyze(VALID_ADDRESS, future_cutoff)
    assert result.dormant is False


def test_no_transactions_returns_unknown_dormancy():
    empty_summary = NormalizedAddressSummary(
        address=VALID_ADDRESS,
        n_tx=0,
        total_received=0,
        total_sent=0,
        final_balance=0,
        tx_timestamps=[],
        partial_history=False,
        provider="mock",
    )
    analyzer = make_analyzer(empty_summary)
    result = analyzer.analyze(VALID_ADDRESS, CUTOFF)
    assert result.dormant is None
    assert result.first_seen is None
    assert result.last_activity is None


def test_partial_history_sets_notes():
    partial_summary = NormalizedAddressSummary(
        address=VALID_ADDRESS,
        n_tx=200,
        total_received=1_000_000,
        total_sent=0,
        final_balance=1_000_000,
        tx_timestamps=[datetime(2012, 1, 1, tzinfo=timezone.utc)] * 50,
        partial_history=True,
        provider="mock",
    )
    analyzer = make_analyzer(partial_summary)
    result = analyzer.analyze(VALID_ADDRESS, CUTOFF)
    assert result.notes is not None
    assert "Partial" in result.notes


def test_provider_error_captured_in_result():
    class ErrorProvider:
        name = "error"

        def get_address_summary(self, address):
            raise ConnectionError("network failure")

    analyzer = AddressAnalyzer(ErrorProvider())
    result = analyzer.analyze(VALID_ADDRESS, CUTOFF)
    assert result.error is not None
    assert "network failure" in result.error
    assert result.dormant is None
