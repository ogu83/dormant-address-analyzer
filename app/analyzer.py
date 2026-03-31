from __future__ import annotations

import logging
from datetime import datetime

from app.api.base import AddressDataProvider
from app.classifier import classify_dormancy
from app.models import AddressAnalysisResult
from app.validator import validate_address

logger = logging.getLogger(__name__)


class AddressAnalyzer:
    def __init__(self, provider: AddressDataProvider) -> None:
        self.provider = provider

    def analyze(self, address: str, cutoff_date: datetime) -> AddressAnalysisResult:
        logger.info("Analyzing %s", address)

        is_valid, validation_error = validate_address(address)
        if not is_valid:
            logger.warning("Invalid address %s: %s", address, validation_error)
            return AddressAnalysisResult(
                address=address,
                is_valid=False,
                validation_error=validation_error,
                n_tx=None,
                total_received=None,
                total_sent=None,
                final_balance=None,
                first_seen=None,
                last_activity=None,
                dormant=None,
                cutoff_date=cutoff_date,
                provider=self.provider.name,
                notes=None,
                error=None,
            )

        try:
            summary = self.provider.get_address_summary(address)
        except Exception as exc:
            logger.error("Provider error for %s: %s", address, exc)
            return AddressAnalysisResult(
                address=address,
                is_valid=True,
                validation_error=None,
                n_tx=None,
                total_received=None,
                total_sent=None,
                final_balance=None,
                first_seen=None,
                last_activity=None,
                dormant=None,
                cutoff_date=cutoff_date,
                provider=self.provider.name,
                notes=None,
                error=str(exc),
            )

        first_seen = summary.tx_timestamps[0] if summary.tx_timestamps else None
        last_activity = summary.tx_timestamps[-1] if summary.tx_timestamps else None
        notes = "Partial transaction history — dormancy classification may be inaccurate" if summary.partial_history else None
        dormant = classify_dormancy(last_activity, cutoff_date)

        logger.info(
            "%s | txs=%s last_activity=%s dormant=%s",
            address,
            summary.n_tx,
            last_activity.date() if last_activity else "unknown",
            dormant,
        )

        return AddressAnalysisResult(
            address=address,
            is_valid=True,
            validation_error=None,
            n_tx=summary.n_tx,
            total_received=summary.total_received,
            total_sent=summary.total_sent,
            final_balance=summary.final_balance,
            first_seen=first_seen,
            last_activity=last_activity,
            dormant=dormant,
            cutoff_date=cutoff_date,
            provider=summary.provider,
            notes=notes,
            error=None,
        )
