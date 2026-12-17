from datetime import date
from pathlib import Path
import pytest

from nais.sources.fyers.discovery import discover_active_futures, discover_expired_futures, reserve_expired_requests
from nais.sources.fyers.history import FyersDataError


class FakeDiscovery:
    def futures_chain(self, data):
        assert data == {"symbol": "NSE:NIFTY50-INDEX"}
        return {"s": "ok", "data": [
            {"symbol": "NSE:NIFTY50-INDEX", "expiry": ""},
            {"symbol": "NSE:NIFTY27JANFUT", "expiry": "1801065600"},
        ]}

    def expiry_dates(self, data):
        assert data["symbol"] == "NSE:NIFTY50-INDEX"
        return {"s": "ok", "data": {"expiry_dates": {"futures": ["2026-01-27", "2026-02-24"]}}}

    def history_underlying_symbols(self, data):
        return {"s": "ok", "data": {"contracts": {"futures": [f"NSE:NIFTY{data['expiry_date']}FUT"]}}}


def test_discover_expired_contract_symbols_exactly():
    rows = discover_expired_futures(
        FakeDiscovery(), underlying="NSE:NIFTY50-INDEX",
        start=date(2026, 1, 1), end=date(2026, 2, 28),
    )
    assert len(rows) == 2
    assert rows[0]["expiry"] == "2026-01-27"
    assert rows[0]["symbol"] == "NSE:NIFTY2026-01-27FUT"


def test_expiry_discovery_fails_closed():
    class Bad(FakeDiscovery):
        def expiry_dates(self, data):
            return {"s": "error", "message": "unauthorized"}
    with pytest.raises(FyersDataError):
        discover_expired_futures(
            Bad(), underlying="NSE:NIFTY50-INDEX",
            start=date(2026, 1, 1), end=date(2026, 2, 28),
        )


def test_expired_request_budget_is_persisted_and_enforced(tmp_path: Path):
    ledger = tmp_path / "expired-budget.json"
    assert reserve_expired_requests(
        ledger, request_count=7, request_day=date(2026, 12, 17)
    ) == 7
    assert reserve_expired_requests(
        ledger, request_count=3, request_day=date(2026, 12, 17)
    ) == 10
    with pytest.raises(FyersDataError):
        reserve_expired_requests(
            ledger, request_count=1, request_day=date(2026, 12, 17)
        )


def test_discover_active_futures_skips_underlying_and_keeps_exact_symbols():
    rows = discover_active_futures(
        FakeDiscovery(), underlying="NSE:NIFTY50-INDEX",
        start=date(2026, 12, 1), end=date(2026, 12, 31),
    )
    assert len(rows) == 1
    assert rows[0]["symbol"] == "NSE:NIFTY27JANFUT"
    assert rows[0]["contract_type"] == "active"
