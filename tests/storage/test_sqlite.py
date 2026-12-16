from pathlib import Path
import sqlite3
import pytest

from nais.storage.sqlite import initialize, record_artifact

def values(**overrides):
    data = dict(
        report_id="fo_udiff_bhavcopy_final",
        exchange_date="2026-12-16",
        filename="fo.zip",
        source_url="https://nsearchives.nseindia.com/fo.zip",
        local_path="data/raw/fo.zip",
        sha256="a" * 64,
        byte_count=1024,
        retrieved_at="2026-12-16T12:00:00+00:00",
        media_type="application/zip",
        schema_version=None,
    )
    data.update(overrides)
    return data

def test_initialize_and_record_artifact(tmp_path: Path):
    db = tmp_path / "state" / "nais.sqlite3"
    initialize(db)
    artifact_id, inserted = record_artifact(db, **values())
    assert artifact_id > 0
    assert inserted is True
    with sqlite3.connect(db) as connection:
        count = connection.execute("SELECT count(*) FROM nse_artifact_ledger").fetchone()[0]
    assert count == 1

def test_duplicate_artifact_is_idempotent(tmp_path: Path):
    db = tmp_path / "nais.sqlite3"
    initialize(db)
    first = record_artifact(db, **values())
    second = record_artifact(db, **values())
    assert first[0] == second[0]
    assert first[1] is True
    assert second[1] is False

def test_different_checksum_is_preserved_as_new_revision(tmp_path: Path):
    db = tmp_path / "nais.sqlite3"
    initialize(db)
    first = record_artifact(db, **values())
    second = record_artifact(db, **values(sha256="b" * 64))
    assert first[0] != second[0]
    assert second[1] is True

def test_invalid_checksum_and_url_are_rejected(tmp_path: Path):
    db = tmp_path / "nais.sqlite3"
    initialize(db)
    with pytest.raises(ValueError, match="sha256"):
        record_artifact(db, **values(sha256="bad"))
    with pytest.raises(ValueError, match="HTTPS"):
        record_artifact(db, **values(source_url="http://example.com/a"))
