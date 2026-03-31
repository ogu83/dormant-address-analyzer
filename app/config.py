from __future__ import annotations

import os
from dataclasses import dataclass, field


@dataclass
class AppConfig:
    api_base_url: str = field(
        default_factory=lambda: os.environ.get("DORMANT_API_URL", "https://blockchain.info")
    )
    timeout_seconds: int = field(
        default_factory=lambda: int(os.environ.get("DORMANT_TIMEOUT", "15"))
    )
    retry_count: int = field(
        default_factory=lambda: int(os.environ.get("DORMANT_RETRY_COUNT", "3"))
    )
    retry_backoff_seconds: float = field(
        default_factory=lambda: float(os.environ.get("DORMANT_RETRY_BACKOFF", "1.0"))
    )
    max_requests_per_second: float = field(
        default_factory=lambda: float(os.environ.get("DORMANT_MAX_RPS", "1.0"))
    )
