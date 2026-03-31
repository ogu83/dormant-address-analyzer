from datetime import datetime, timezone

import pytest

from app.classifier import classify_dormancy

CUTOFF = datetime(2016, 3, 31, tzinfo=timezone.utc)


def test_dormant_when_last_activity_before_cutoff():
    last = datetime(2014, 1, 1, tzinfo=timezone.utc)
    assert classify_dormancy(last, CUTOFF) is True


def test_active_when_last_activity_after_cutoff():
    last = datetime(2020, 6, 15, tzinfo=timezone.utc)
    assert classify_dormancy(last, CUTOFF) is False


def test_active_when_last_activity_equals_cutoff():
    assert classify_dormancy(CUTOFF, CUTOFF) is False


def test_unknown_when_last_activity_is_none():
    assert classify_dormancy(None, CUTOFF) is None
