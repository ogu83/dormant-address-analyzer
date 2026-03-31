from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class NormalizedAddressSummary:
    address: str
    n_tx: Optional[int]
    total_received: Optional[int]
    total_sent: Optional[int]
    final_balance: Optional[int]
    tx_timestamps: list[datetime]
    partial_history: bool
    provider: str


@dataclass
class AddressAnalysisResult:
    address: str
    is_valid: bool
    validation_error: Optional[str]
    n_tx: Optional[int]
    total_received: Optional[int]
    total_sent: Optional[int]
    final_balance: Optional[int]
    first_seen: Optional[datetime]
    last_activity: Optional[datetime]
    dormant: Optional[bool]
    cutoff_date: datetime
    provider: str
    notes: Optional[str]
    error: Optional[str]
