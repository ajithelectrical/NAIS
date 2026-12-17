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
