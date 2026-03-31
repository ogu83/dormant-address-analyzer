from __future__ import annotations

import logging
import time
from datetime import datetime, timezone
from typing import Any

import requests

from app.models import NormalizedAddressSummary

logger = logging.getLogger(__name__)

# Blockchain.com returns at most 50 txs by default; flag history as partial
# when reported n_tx exceeds what was returned.
_DEFAULT_TX_LIMIT = 50


class BlockchainInfoProvider:
    """Blockchain.com Explorer API adapter."""

    name = "blockchain.com"

    def __init__(
        self,
        base_url: str = "https://blockchain.info",
        timeout_seconds: int = 15,
        retry_count: int = 3,
        retry_backoff_seconds: float = 1.0,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout_seconds = timeout_seconds
        self.retry_count = retry_count
        self.retry_backoff_seconds = retry_backoff_seconds

    def get_address_summary(self, address: str) -> NormalizedAddressSummary:
        url = f"{self.base_url}/rawaddr/{address}"
        payload = self._get_with_retry(url)
        return self._normalize(address, payload)

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _get_with_retry(self, url: str) -> dict[str, Any]:
        last_exc: Exception | None = None
        for attempt in range(1, self.retry_count + 1):
            try:
                logger.debug("GET %s (attempt %d/%d)", url, attempt, self.retry_count)
                response = requests.get(url, timeout=self.timeout_seconds)
                response.raise_for_status()
                return response.json()
            except requests.exceptions.HTTPError as exc:
                if exc.response is not None and exc.response.status_code < 500:
                    # Client errors (4xx) are not retryable
                    raise
                last_exc = exc
            except (requests.exceptions.Timeout, requests.exceptions.ConnectionError) as exc:
                last_exc = exc

            if attempt < self.retry_count:
                wait = self.retry_backoff_seconds * (2 ** (attempt - 1))
                logger.warning(
                    "Request failed (%s). Retrying in %.1fs…", last_exc, wait
                )
                time.sleep(wait)

        raise requests.exceptions.RetryError(
            f"All {self.retry_count} attempts failed for {url}"
        ) from last_exc

    def _normalize(self, address: str, payload: dict[str, Any]) -> NormalizedAddressSummary:
        tx_timestamps: list[datetime] = []
        for tx in payload.get("txs", []):
            ts = tx.get("time")
            if ts is not None:
                tx_timestamps.append(datetime.fromtimestamp(ts, tz=timezone.utc))

        tx_timestamps.sort()

        reported_n_tx: int | None = payload.get("n_tx")
        partial = (
            reported_n_tx is not None
            and reported_n_tx > len(tx_timestamps)
            and len(tx_timestamps) >= _DEFAULT_TX_LIMIT
        )

        return NormalizedAddressSummary(
            address=address,
            n_tx=reported_n_tx,
            total_received=payload.get("total_received"),
            total_sent=payload.get("total_sent"),
            final_balance=payload.get("final_balance"),
            tx_timestamps=tx_timestamps,
            partial_history=partial,
            provider=self.name,
        )
