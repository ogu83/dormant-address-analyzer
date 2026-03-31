from __future__ import annotations

from typing import Protocol

from app.models import NormalizedAddressSummary


class AddressDataProvider(Protocol):
    """Contract that every blockchain data provider must satisfy."""

    name: str

    def get_address_summary(self, address: str) -> NormalizedAddressSummary:
        """Fetch and normalize address data from the provider.

        Raises:
            requests.HTTPError: on non-2xx responses after retries are exhausted.
            requests.Timeout: when the request exceeds the configured timeout.
            ValueError: when the provider response cannot be parsed.
        """
        ...
