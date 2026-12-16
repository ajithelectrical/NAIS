"""Small orchestration boundary for NSE ZIP report capture and validation."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Callable

from nais.sources.nse.download import DownloadResult, Fetcher, download_report
from nais.sources.nse.udiff import CSVInspection, ReportValidationError, inspect_udiff_zip
from nais.storage.sqlite import initialize, record_artifact, update_validation_status

@dataclass(frozen=True, slots=True)
class NSEIngestionResult:
    artifact: DownloadResult
    inspection: CSVInspection
    artifact_id: int
    inserted_new_record: bool

def ingest_udiff_report(
    *,
    report_id: str,
    exchange_date: date,
    url: str,
    destination: Path,
    database_path: Path,
    fetcher: Fetcher | None = None,
) -> NSEIngestionResult:
    """Capture, structurally validate and ledger a single UDiFF ZIP report.

    Raw bytes are retained even when validation fails. The ledger records the
    artifact first, then marks it valid or quarantined; parser failures never
    erase the original exchange response.
    """
    kwargs = {} if fetcher is None else {"fetcher": fetcher}
    artifact = download_report(url, destination, **kwargs)
    initialize(database_path)
    artifact_id, inserted = record_artifact(
        database_path,
        report_id=report_id,
        exchange_date=exchange_date.isoformat(),
        filename=destination.name,
        source_url=url,
        local_path=str(destination),
        sha256=artifact.provenance.sha256,
        byte_count=artifact.provenance.byte_count,
        retrieved_at=artifact.provenance.retrieved_at.isoformat(),
        media_type=artifact.media_type,
        validation_status="captured",
    )
    try:
        inspection = inspect_udiff_zip(destination.read_bytes())
    except ReportValidationError as exc:
        update_validation_status(
            database_path, artifact_id=artifact_id,
            status="quarantined", message=str(exc),
        )
        raise
    update_validation_status(database_path, artifact_id=artifact_id, status="valid")
    return NSEIngestionResult(artifact, inspection, artifact_id, inserted)
