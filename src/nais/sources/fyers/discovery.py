"""FYERS futures expiry and expired-contract discovery."""
from __future__ import annotations

from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any, Mapping
import json
import os

from .history import FyersDataError


class DiscoveryClient:
    def futures_chain(self, data: dict[str, str]) -> dict[str, Any]: ...
    def expiry_dates(self, data: dict[str, str]) -> dict[str, Any]: ...
    def history_underlying_symbols(self, data: dict[str, str]) -> dict[str, Any]: ...


def _ok(response: Mapping[str, Any], operation: str) -> Mapping[str, Any]:
    if response.get("s") != "ok":
        raise FyersDataError(
            f"FYERS {operation} failed: status={response.get('s', 'missing')} "
            f"code={response.get('code')} message={response.get('message', '')}"
        )
    return response


def discover_active_futures(
    client: DiscoveryClient, *, underlying: str, start: date, end: date
) -> list[dict[str, str]]:
    """Resolve current futures symbols whose expiry overlaps the requested range.

    The chain does not establish a contract's first trading date; actual candle
    availability is verified by the collector.
    """
    if end < start:
        raise ValueError("end must not precede start")
    response = _ok(client.futures_chain({"symbol": underlying}), "active futures-chain discovery")
    data = response.get("data")
    if not isinstance(data, list):
        raise FyersDataError("futures-chain response data must be a list")
    discovered: list[dict[str, str]] = []
    for item in data:
        if not isinstance(item, Mapping):
            raise FyersDataError("futures-chain entry must be an object")
        symbol = item.get("symbol")
        raw_expiry = item.get("expiry")
        if not isinstance(symbol, str) or not symbol.startswith("NSE:"):
            raise FyersDataError("FYERS returned an invalid active futures symbol")
        if not raw_expiry:
            continue
        try:
            expiry = datetime.fromtimestamp(int(raw_expiry), timezone.utc).date()
        except (TypeError, ValueError, OverflowError) as exc:
            raise FyersDataError("FYERS futures-chain entry has an invalid expiry") from exc
        if expiry >= start:
            discovered.append({"symbol": symbol, "expiry": expiry.isoformat(), "contract_type": "active"})
    return sorted(discovered, key=lambda row: (row["expiry"], row["symbol"]))

def discover_expired_futures(
    client: DiscoveryClient, *, underlying: str, start: date, end: date
) -> list[dict[str, str]]:
    """Resolve exact expired futures symbols using FYERS expiry and contract APIs."""
    if end < start:
        raise ValueError("end must not precede start")
    response = _ok(client.expiry_dates({
        "symbol": underlying,
        "range_from": start.isoformat(),
        "range_to": end.isoformat(),
        "date_format": "1",
    }), "expiry-date discovery")
    try:
        expiry_dates = response["data"]["expiry_dates"]["futures"]
    except (KeyError, TypeError) as exc:
        raise FyersDataError("expiry response missing data.expiry_dates.futures") from exc

    discovered: list[dict[str, str]] = []
    for raw_expiry in expiry_dates:
        expiry = date.fromisoformat(str(raw_expiry))
        if not start <= expiry <= end:
            continue
        contract_response = _ok(client.history_underlying_symbols({
            "symbol": underlying,
            "expiry_date": expiry.isoformat(),
        }), f"contract discovery for {expiry}")
        try:
            symbols = contract_response["data"]["contracts"]["futures"]
        except (KeyError, TypeError) as exc:
            raise FyersDataError(f"contract response missing futures for {expiry}") from exc
        for symbol in symbols:
            if not isinstance(symbol, str) or not symbol.startswith("NSE:"):
                raise FyersDataError("FYERS returned an invalid futures symbol")
            discovered.append({
                "symbol": symbol,
                "expiry": expiry.isoformat(),
                "contract_type": "expired",
            })
    return sorted(discovered, key=lambda row: (row["expiry"], row["symbol"]))


def reserve_expired_requests(
    ledger_path: Path, *, request_count: int, budget: int = 10, request_day: date | None = None
) -> int:
    """Reserve the FYERS Standard expired-intraday daily request allowance locally."""
    if request_count < 0 or budget < 1:
        raise ValueError("request_count must be non-negative and budget positive")
    day = (request_day or date.today()).isoformat()
    ledger_path.parent.mkdir(parents=True, exist_ok=True)
    lock_path = ledger_path.with_suffix(ledger_path.suffix + ".lock")
    with open(lock_path, "a+b") as lock_file:
        try:
            import msvcrt
            msvcrt.locking(lock_file.fileno(), msvcrt.LK_LOCK, 1)
            unlock = lambda: msvcrt.locking(lock_file.fileno(), msvcrt.LK_UNLCK, 1)
        except ImportError:
            import fcntl
            fcntl.flock(lock_file.fileno(), fcntl.LOCK_EX)
            unlock = lambda: fcntl.flock(lock_file.fileno(), fcntl.LOCK_UN)
        try:
            state = json.loads(ledger_path.read_text(encoding="utf-8")) if ledger_path.exists() else {}
            used = int(state.get(day, 0))
            if used + request_count > budget:
                raise FyersDataError(f"expired daily request budget exceeded: {used}+{request_count}>{budget}")
            state[day] = used + request_count
            temp_path = ledger_path.with_suffix(ledger_path.suffix + ".tmp")
            temp_path.write_text(json.dumps(state, indent=2), encoding="utf-8")
            os.replace(temp_path, ledger_path)
            return state[day]
        finally:
            unlock()
