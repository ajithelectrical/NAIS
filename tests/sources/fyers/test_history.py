from datetime import date
from pathlib import Path
import pytest

from nais.sources.fyers.history import (
    FyersDataError, collect_contract, parse_candles, plan_date_chunks,
)


def test_chunk_boundaries_are_inclusive_and_non_overlapping():
    chunks = plan_date_chunks(date(2025, 1, 1), date(2025, 4, 10))
    assert chunks[0].start == date(2025, 1, 1)
    assert chunks[0].end == date(2025, 4, 10)  # 100 days inclusive
    assert len(chunks) == 1


def test_long_range_splits_at_100_days():
    chunks = plan_date_chunks(date(2025, 1, 1), date(2025, 4, 11))
    assert len(chunks) == 2
    assert chunks[0].end + __import__("datetime").timedelta(days=1) == chunks[1].start


def test_expired_no_data_is_valid_empty_result():
    assert parse_candles({"s": "no_data", "candles": []}, expired=True) == ([], "no_data")


def test_active_error_is_not_treated_as_empty():
    with pytest.raises(FyersDataError):
        parse_candles({"s": "error", "message": "bad symbol"})


def test_invalid_ohlc_rejected():
    with pytest.raises(FyersDataError):
        parse_candles({"s": "ok", "candles": [[1, 100, 90, 95, 98, 10]]})


class FakeClient:
    def history(self, data):
        assert data["resolution"] == "5"
        return {"s": "ok", "candles": [[1760000000, 100, 105, 99, 103, 12, 44]]}
    def fno_historical_data(self, data):
        raise AssertionError("unexpected expired endpoint")


def test_collect_writes_csv_and_manifest(tmp_path: Path):
    result = collect_contract(
        FakeClient(), symbol="NSE:NIFTY26DECFUT", start=date(2025, 1, 1),
        end=date(2025, 1, 1), output_dir=tmp_path, include_oi=True,
    )
    assert result["row_count"] == 1
    assert result["request_count"] == 1
    assert Path(result["csv_path"]).exists()
    assert Path(result["csv_path"]).with_suffix(".manifest.json").exists()


class FakeExpiredClient:
    def __init__(self):
        self.calls = 0
    def history(self, data):
        raise AssertionError("unexpected active endpoint")
    def fno_historical_data(self, data):
        self.calls += 1
        return {"s": "no_data", "candles": []}


def test_expired_collection_reserves_each_request_in_persistent_ledger(tmp_path: Path):
    from datetime import timedelta
    start = date(2026, 1, 1)
    end = start + timedelta(days=100)
    client = FakeExpiredClient()
    ledger = tmp_path / "budget.json"
    result = collect_contract(
        client, symbol="NSE:NIFTY26JANFUT", start=start, end=end,
        output_dir=tmp_path / "data", expired=True, budget_ledger_path=ledger,
    )
    assert client.calls == 2
    assert result["request_count"] == 2
    import json
    assert json.loads(ledger.read_text())[date.today().isoformat()] == 2
