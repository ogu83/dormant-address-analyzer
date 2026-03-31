from __future__ import annotations

from datetime import datetime, timezone

from app.models import NormalizedAddressSummary


class MockProvider:
    """Deterministic fake provider for use in tests.

    Returns a fixed summary with two transactions dated 2012 and 2014,
    making any cutoff after 2014-01-01 classify the address as dormant.
    """

    name = "mock"

    def __init__(self, summary: NormalizedAddressSummary | None = None) -> None:
        self._summary = summary

    def get_address_summary(self, address: str) -> NormalizedAddressSummary:
        if self._summary is not None:
            return self._summary
        return NormalizedAddressSummary(
            address=address,
            n_tx=2,
            total_received=100_000,
            total_sent=50_000,
            final_balance=50_000,
            tx_timestamps=[
                datetime(2012, 1, 1, tzinfo=timezone.utc),
                datetime(2014, 1, 1, tzinfo=timezone.utc),
            ],
            partial_history=False,
            provider=self.name,
        )
