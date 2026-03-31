import json
from datetime import datetime, timezone
from pathlib import Path

import pytest

from app.exporter import export_csv, export_json, print_table
from app.models import AddressAnalysisResult

CUTOFF = datetime(2016, 3, 31, tzinfo=timezone.utc)


def make_result(**kwargs):
    defaults = dict(
        address="1BoatSLRHtKNngkdXEeobR76b53LETtpyT",
        is_valid=True,
        validation_error=None,
        n_tx=5,
        total_received=100_000,
        total_sent=50_000,
        final_balance=50_000,
        first_seen=datetime(2012, 1, 1, tzinfo=timezone.utc),
        last_activity=datetime(2014, 6, 1, tzinfo=timezone.utc),
        dormant=True,
        cutoff_date=CUTOFF,
        provider="mock",
        notes=None,
        error=None,
    )
    defaults.update(kwargs)
    return AddressAnalysisResult(**defaults)


def test_export_json_writes_file(tmp_path):
    path = tmp_path / "out.json"
    results = [make_result()]
    export_json(results, str(path))
    data = json.loads(path.read_text())
    assert len(data) == 1
    assert data[0]["address"] == "1BoatSLRHtKNngkdXEeobR76b53LETtpyT"
    assert data[0]["dormant"] is True


def test_export_json_multiple_results(tmp_path):
    path = tmp_path / "out.json"
    results = [make_result(), make_result(address="1A1zP1eP5QGefi2DMPTfTL5SLmv7Divfna")]
    export_json(results, str(path))
    data = json.loads(path.read_text())
    assert len(data) == 2


def test_export_csv_writes_file(tmp_path):
    path = tmp_path / "out.csv"
    results = [make_result()]
    export_csv(results, str(path))
    content = path.read_text()
    assert "address" in content
    assert "1BoatSLRHtKNngkdXEeobR76b53LETtpyT" in content


def test_export_csv_empty_results(tmp_path):
    path = tmp_path / "out.csv"
    export_csv([], str(path))
    assert path.read_text() == ""


def test_export_csv_preserves_error_field(tmp_path):
    path = tmp_path / "out.csv"
    results = [make_result(error="some error", dormant=None)]
    export_csv(results, str(path))
    assert "some error" in path.read_text()


def test_print_table_does_not_crash(capsys):
    results = [
        make_result(),
        make_result(dormant=False),
        make_result(dormant=None),
        make_result(is_valid=False, validation_error="bad address"),
    ]
    print_table(results)
    captured = capsys.readouterr()
    assert "DORMANT" in captured.out
    assert "active" in captured.out
    assert "unknown" in captured.out
