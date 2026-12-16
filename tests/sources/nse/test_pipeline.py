from datetime import date
from pathlib import Path
import io
import sqlite3
import zipfile
import pytest

from nais.sources.nse.pipeline import ingest_udiff_report
from nais.sources.nse.udiff import ReportValidationError

URL = "https://nsearchives.nseindia.com/sample.zip"

def zip_bytes(payload: bytes) -> bytes:
    stream = io.BytesIO()
    with zipfile.ZipFile(stream, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("sample.csv", payload)
    return stream.getvalue()

def status(db: Path) -> tuple[str, str | None]:
    with sqlite3.connect(db) as connection:
        return connection.execute(
            "SELECT validation_status, validation_message FROM nse_artifact_ledger"
        ).fetchone()

def test_pipeline_captures_validates_and_ledgers(tmp_path: Path):
    body = zip_bytes(b"TradDt,ClsPric\n2026-12-16,25000.00\n")
    result = ingest_udiff_report(
        report_id="fo_udiff_bhavcopy_final",
        exchange_date=date(2026, 12, 16),
        url=URL,
        destination=tmp_path / "raw" / "fo.zip",
        database_path=tmp_path / "state" / "nais.sqlite3",
        fetcher=lambda *_: (body, "application/zip"),
    )
    assert result.inspection.row_count == 1
    assert result.artifact_id > 0
    assert result.inserted_new_record is True
    assert status(tmp_path / "state" / "nais.sqlite3") == ("valid", None)

def test_invalid_report_is_retained_and_marked_quarantined(tmp_path: Path):
    body = b"not-a-zip"
    target = tmp_path / "raw" / "bad.zip"
    db = tmp_path / "state" / "nais.sqlite3"
    with pytest.raises(ReportValidationError):
        ingest_udiff_report(
            report_id="fo_udiff_bhavcopy_final",
            exchange_date=date(2026, 12, 16),
            url=URL,
            destination=target,
            database_path=db,
            fetcher=lambda *_: (body, "application/zip"),
        )
    assert target.read_bytes() == body
    current_status, message = status(db)
    assert current_status == "quarantined"
    assert message and "invalid ZIP" in message
