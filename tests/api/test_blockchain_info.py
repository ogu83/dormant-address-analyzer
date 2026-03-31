import json
from datetime import datetime, timezone
from unittest.mock import MagicMock, patch

import pytest
import requests

from app.api.blockchain_info import BlockchainInfoProvider

ADDRESS = "1BoatSLRHtKNngkdXEeobR76b53LETtpyT"

SAMPLE_PAYLOAD = {
    "address": ADDRESS,
    "n_tx": 2,
    "total_received": 100_000,
    "total_sent": 50_000,
    "final_balance": 50_000,
    "txs": [
        {"time": int(datetime(2012, 6, 10, tzinfo=timezone.utc).timestamp())},
        {"time": int(datetime(2014, 11, 20, tzinfo=timezone.utc).timestamp())},
    ],
}


def make_mock_response(payload=None, status_code=200):
    mock = MagicMock()
    mock.status_code = status_code
    mock.json.return_value = payload or SAMPLE_PAYLOAD
    if status_code >= 400:
        http_err = requests.HTTPError(response=mock)
        mock.raise_for_status.side_effect = http_err
    else:
        mock.raise_for_status.return_value = None
    return mock


@patch("app.api.blockchain_info.requests.get")
def test_get_address_summary_success(mock_get):
    mock_get.return_value = make_mock_response()
    provider = BlockchainInfoProvider()
    summary = provider.get_address_summary(ADDRESS)

    assert summary.address == ADDRESS
    assert summary.n_tx == 2
    assert summary.total_received == 100_000
    assert summary.final_balance == 50_000
    assert len(summary.tx_timestamps) == 2
    assert summary.partial_history is False
    assert summary.provider == "blockchain.com"


@patch("app.api.blockchain_info.requests.get")
def test_timestamps_are_sorted(mock_get):
    payload = {**SAMPLE_PAYLOAD, "txs": [
        {"time": int(datetime(2014, 11, 20, tzinfo=timezone.utc).timestamp())},
        {"time": int(datetime(2012, 6, 10, tzinfo=timezone.utc).timestamp())},
    ]}
    mock_get.return_value = make_mock_response(payload)
    provider = BlockchainInfoProvider()
    summary = provider.get_address_summary(ADDRESS)
    assert summary.tx_timestamps == sorted(summary.tx_timestamps)


@patch("app.api.blockchain_info.requests.get")
def test_partial_history_flagged(mock_get):
    payload = {**SAMPLE_PAYLOAD, "n_tx": 200, "txs": [{"time": 1_000_000}] * 50}
    mock_get.return_value = make_mock_response(payload)
    provider = BlockchainInfoProvider()
    summary = provider.get_address_summary(ADDRESS)
    assert summary.partial_history is True


@patch("app.api.blockchain_info.requests.get")
def test_client_4xx_not_retried(mock_get):
    mock_get.return_value = make_mock_response(status_code=404)
    provider = BlockchainInfoProvider(retry_count=3)
    with pytest.raises(requests.HTTPError):
        provider.get_address_summary(ADDRESS)
    assert mock_get.call_count == 1


@patch("app.api.blockchain_info.time.sleep", return_value=None)
@patch("app.api.blockchain_info.requests.get")
def test_server_5xx_retried(mock_get, mock_sleep):
    mock_get.return_value = make_mock_response(status_code=503)
    provider = BlockchainInfoProvider(retry_count=3, retry_backoff_seconds=0.0)
    with pytest.raises(requests.exceptions.RetryError):
        provider.get_address_summary(ADDRESS)
    assert mock_get.call_count == 3


@patch("app.api.blockchain_info.time.sleep", return_value=None)
@patch("app.api.blockchain_info.requests.get")
def test_retries_then_succeeds(mock_get, mock_sleep):
    mock_get.side_effect = [
        requests.exceptions.ConnectionError("timeout"),
        make_mock_response(),
    ]
    provider = BlockchainInfoProvider(retry_count=3, retry_backoff_seconds=0.0)
    summary = provider.get_address_summary(ADDRESS)
    assert summary.n_tx == 2
    assert mock_get.call_count == 2
