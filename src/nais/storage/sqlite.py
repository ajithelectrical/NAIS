"""Versioned SQLite storage for captured NSE source artifacts."""
from __future__ import annotations

import sqlite3
from datetime import date, datetime
from pathlib import Path

LATEST_SCHEMA_VERSION = 1

_MIGRATIONS: dict[int, str] = {
    1: """
    CREATE TABLE IF NOT EXISTS nse_artifact_ledger (
        artifact_id INTEGER PRIMARY KEY,
        report_id TEXT NOT NULL,
        exchange_date TEXT NOT NULL,
        filename TEXT NOT NULL,
        source_url TEXT NOT NULL,
        local_path TEXT NOT NULL,
        sha256 TEXT NOT NULL CHECK(length(sha256) = 64),
        byte_count INTEGER NOT NULL CHECK(byte_count >= 0),
        retrieved_at TEXT NOT NULL,
        media_type TEXT,
        schema_version TEXT,
        validation_status TEXT NOT NULL DEFAULT 'captured'
            CHECK(validation_status IN ('captured','valid','quarantined')),
        validation_message TEXT,
        created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now')),
        UNIQUE(report_id, exchange_date, sha256)
    );
    CREATE INDEX IF NOT EXISTS idx_nse_artifact_date
        ON nse_artifact_ledger(exchange_date, report_id);
    """,
}


def connect(database_path: Path | str) -> sqlite3.Connection:
    """Open a local SQLite database with foreign keys and busy timeout enabled."""
    path = Path(database_path).expanduser()
    path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(path, timeout=10.0)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    connection.execute("PRAGMA busy_timeout = 10000")
    return connection


def initialize(database_path: Path | str) -> None:
    """Apply pending schema migrations and reject databases from a newer app."""
    with connect(database_path) as connection:
        current = int(connection.execute("PRAGMA user_version").fetchone()[0])
        if current > LATEST_SCHEMA_VERSION:
            raise RuntimeError(
                f"database schema version {current} is newer than supported "
                f"version {LATEST_SCHEMA_VERSION}"
            )
        for version in range(current + 1, LATEST_SCHEMA_VERSION + 1):
            migration = _MIGRATIONS.get(version)
            if migration is None:
                raise RuntimeError(f"missing database migration {version}")
            connection.executescript(
                "BEGIN IMMEDIATE;\n"
                + migration
                + f"\nPRAGMA user_version = {version};\nCOMMIT;"
            )


def record_artifact(
    database_path: Path | str,
    *,
    report_id: str,
    exchange_date: str,
    filename: str,
    source_url: str,
    local_path: str,
    sha256: str,
    byte_count: int,
    retrieved_at: str,
    media_type: str | None = None,
    schema_version: str | None = None,
    validation_status: str = "captured",
    validation_message: str | None = None,
) -> tuple[int, bool]:
    """Insert provenance once; return (artifact_id, inserted_new_record)."""
    if not report_id.strip() or not filename.strip():
        raise ValueError("report_id and filename must be non-empty")
    try:
        parsed_date = date.fromisoformat(exchange_date)
    except (TypeError, ValueError) as exc:
        raise ValueError("exchange_date must be an ISO YYYY-MM-DD date") from exc
    if parsed_date.isoformat() != exchange_date:
        raise ValueError("exchange_date must use canonical YYYY-MM-DD format")
    try:
        timestamp = datetime.fromisoformat(retrieved_at)
    except (TypeError, ValueError) as exc:
        raise ValueError("retrieved_at must be an ISO-8601 timestamp") from exc
    if timestamp.tzinfo is None or timestamp.utcoffset() is None:
        raise ValueError("retrieved_at must include a timezone offset")
    if len(sha256) != 64 or any(c not in "0123456789abcdef" for c in sha256.lower()):
        raise ValueError("sha256 must be a 64-character hexadecimal digest")
    if byte_count < 0:
        raise ValueError("byte_count cannot be negative")
    if validation_status not in {"captured", "valid", "quarantined"}:
        raise ValueError("invalid validation_status")
    if not source_url.startswith("https://"):
        raise ValueError("source_url must use HTTPS")
    with connect(database_path) as connection:
        cursor = connection.execute(
            """INSERT OR IGNORE INTO nse_artifact_ledger
            (report_id, exchange_date, filename, source_url, local_path,
             sha256, byte_count, retrieved_at, media_type, schema_version,
             validation_status, validation_message)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (report_id, exchange_date, filename, source_url, local_path,
             sha256.lower(), byte_count, retrieved_at, media_type, schema_version,
             validation_status, validation_message),
        )
        inserted = cursor.rowcount == 1
        row = connection.execute(
            """SELECT artifact_id FROM nse_artifact_ledger
            WHERE report_id=? AND exchange_date=? AND sha256=?""",
            (report_id, exchange_date, sha256.lower()),
        ).fetchone()
        if row is None:
            raise RuntimeError("artifact ledger insert did not produce a record")
        return int(row["artifact_id"]), inserted


def update_validation_status(
    database_path: Path | str,
    *,
    artifact_id: int,
    status: str,
    message: str | None = None,
) -> None:
    """Record structural validation outcome for a captured artifact."""
    if status not in {"valid", "quarantined"}:
        raise ValueError("status must be 'valid' or 'quarantined'")
    with connect(database_path) as connection:
        cursor = connection.execute(
            "UPDATE nse_artifact_ledger SET validation_status=?, validation_message=? WHERE artifact_id=?",
            (status, message, artifact_id),
        )
        if cursor.rowcount != 1:
            raise KeyError(f"artifact_id not found: {artifact_id}")
