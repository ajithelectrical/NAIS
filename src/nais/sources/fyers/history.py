"""FYERS historical candle parsing, request planning and safe CSV persistence."""
from __future__ import annotations

import csv
import hashlib
import json
import os
import tempfile
from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Iterable, Mapping, Protocol
from zoneinfo import ZoneInfo

IST = ZoneInfo("Asia/Kolkata")
CORE_COLUMNS = ("timestamp", "open", "high", "low", "close", "volume")


class FyersDataError(RuntimeError):
    """An FYERS response or local data validation error."""


class FyersClient(Protocol):
    def history(self, data: dict[str, str]) -> dict[str, Any]: ...
    def fno_historical_data(self, data: dict[str, str]) -> dict[str, Any]: ...


@dataclass(frozen=True, slots=True)
class DateChunk:
    start: date
    end: date


def plan_date_chunks(start: date, end: date, max_days: int = 100) -> list[DateChunk]:
    """Inclusive, non-overlapping calendar-date chunks of at most max_days."""
    if end < start:
        raise ValueError("end must not precede start")
    if max_days < 1 or max_days > 100:
        raise ValueError("max_days must be between 1 and 100")
    chunks: list[DateChunk] = []
    cursor = start
    while cursor <= end:
        chunk_end = min(end, cursor + timedelta(days=max_days - 1))
        chunks.append(DateChunk(cursor, chunk_end))
        cursor = chunk_end + timedelta(days=1)
    return chunks


def parse_candles(response: Mapping[str, Any], *, expired: bool = False) -> tuple[list[dict[str, Any]], str]:
    """Map response rows by declared columns; preserve valid no_data distinctly."""
    status = str(response.get("s", ""))
    if status == "no_data" and expired:
        if response.get("candles") not in ([], None):
            raise FyersDataError("no_data response unexpectedly contains candles")
        return [], status
    if status != "ok":
        raise FyersDataError(
            f"FYERS returned status={status or 'missing'} code={response.get('code')} "
            f"message={response.get('message', '')}"
        )
    raw = response.get("candles")
    if not isinstance(raw, list):
        raise FyersDataError("FYERS response candles must be a list")
    columns = response.get("columns") if expired else None
    names = list(columns) if isinstance(columns, list) else list(CORE_COLUMNS)
    if not expired and raw and len(raw[0]) == 7:
        names = list(CORE_COLUMNS) + ["open_interest"]
    if tuple(names[:6]) != CORE_COLUMNS:
        raise FyersDataError("FYERS candle core columns do not match the documented schema")
    result: list[dict[str, Any]] = []
    for index, row in enumerate(raw):
        if not isinstance(row, (list, tuple)) or len(row) != len(names):
            raise FyersDataError(f"candle row {index} has an unexpected field count")
        item = dict(zip(names, row, strict=True))
        try:
            ts = int(item["timestamp"])
            values = {key: float(item[key]) for key in ("open", "high", "low", "close", "volume")}
        except (TypeError, ValueError, KeyError) as exc:
            raise FyersDataError(f"candle row {index} contains invalid numeric data") from exc
        o, h, low, c, volume = (values[k] for k in ("open", "high", "low", "close", "volume"))
        if low > min(o, c) or h < max(o, c) or low > h or volume < 0:
            raise FyersDataError(f"candle row {index} violates OHLC/volume constraints")
        item.update(values)
        item["timestamp"] = ts
        item["timestamp_ist"] = datetime.fromtimestamp(ts, timezone.utc).astimezone(IST).isoformat()
        result.append(item)
    result.sort(key=lambda item: item["timestamp"])
    timestamps = [row["timestamp"] for row in result]
    if len(timestamps) != len(set(timestamps)):
        raise FyersDataError("duplicate candle timestamps in API response")
    return result, status


def write_contract_csv(path: Path, rows: Iterable[Mapping[str, Any]]) -> tuple[int, str]:
    """Atomically write normalized CSV and return row count and SHA-256."""
    materialized = list(rows)
    path.parent.mkdir(parents=True, exist_ok=True)
    columns = list(CORE_COLUMNS) + ["timestamp_ist"]
    optional = sorted({key for row in materialized for key in row if key not in columns})
    columns.extend(optional)
    fd, temp_name = tempfile.mkstemp(prefix=f".{path.name}.", suffix=".tmp", dir=path.parent)
    try:
        with os.fdopen(fd, "w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=columns, extrasaction="ignore")
            writer.writeheader()
            writer.writerows(materialized)
            handle.flush()
            os.fsync(handle.fileno())
        temp_path = Path(temp_name)
        digest = hashlib.sha256(temp_path.read_bytes()).hexdigest()
        os.replace(temp_path, path)
        return len(materialized), digest
    except Exception:
        try:
            os.unlink(temp_name)
        except FileNotFoundError:
            pass
        raise


def collect_contract(
    client: FyersClient, *, symbol: str, start: date, end: date,
    output_dir: Path, expired: bool = False, include_oi: bool = True,
    budget_ledger_path: Path | None = None,
) -> dict[str, Any]:
    """Fetch one exact futures contract in bounded chunks and persist its CSV."""
    all_rows: dict[int, dict[str, Any]] = {}
    request_count = 0
    for chunk in plan_date_chunks(start, end):
        payload = {
            "symbol": symbol, "resolution": "5", "date_format": "1",
            "range_from": chunk.start.isoformat(), "range_to": chunk.end.isoformat(),
        }
        if expired:
            # Reserve before every request; failed/no_data calls still consume provider quota.
            from .discovery import reserve_expired_requests
            ledger = budget_ledger_path or (output_dir / ".fyers_expired_request_budget.json")
            reserve_expired_requests(ledger, request_count=1)
            payload["include_oi"] = "1" if include_oi else "0"
            response = client.fno_historical_data(payload)
        else:
            payload["oi_flag"] = "1" if include_oi else "0"
            response = client.history(payload)
        request_count += 1
        rows, status = parse_candles(response, expired=expired)
        for row in rows:
            all_rows[row["timestamp"]] = row
        if status == "no_data":
            continue
    ordered = [all_rows[key] for key in sorted(all_rows)]
    safe_symbol = symbol.replace(":", "_").replace("/", "_")
    path = output_dir / safe_symbol / f"{start.isoformat()}_{end.isoformat()}_5m.csv"
    count, digest = write_contract_csv(path, ordered)
    manifest = {
        "provider": "fyers", "symbol": symbol, "resolution": "5m",
        "start": start.isoformat(), "end": end.isoformat(), "expired": expired,
        "include_oi_requested": include_oi, "request_count": request_count,
        "row_count": count, "sha256": digest, "csv_path": str(path),
        "collected_at_utc": datetime.now(timezone.utc).isoformat(),
    }
    manifest_path = path.with_suffix(".manifest.json")
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return manifest


def build_sdk_client() -> Any:
    """Build authenticated FYERS SDK client from local environment only."""
    client_id = os.environ.get("FYERS_CLIENT_ID", "").strip()
    access_token = os.environ.get("FYERS_ACCESS_TOKEN", "").strip()
    if not client_id or not access_token:
        raise FyersDataError(
            "Missing FYERS_CLIENT_ID or FYERS_ACCESS_TOKEN. Configure them locally; never paste credentials into chat."
        )
    try:
        from fyers_apiv3 import fyersModel
    except ImportError as exc:
        raise FyersDataError("FYERS SDK missing. Install NAIS with the 'fyers' extra.") from exc
    return fyersModel.FyersModel(
        client_id=client_id, is_async=False, token=access_token, log_path=""
    )
