from __future__ import annotations

from datetime import datetime
from typing import Optional


def classify_dormancy(last_activity: Optional[datetime], cutoff: datetime) -> Optional[bool]:
    """Return True if dormant, False if active, None if undeterminable."""
    if last_activity is None:
        return None
    return last_activity < cutoff
