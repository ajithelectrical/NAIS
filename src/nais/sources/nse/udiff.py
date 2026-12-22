"""Safe ZIP/CSV inspection for UDiFF reports without guessing field semantics."""
from __future__ import annotations

import csv
import io
import zipfile
from dataclasses import dataclass
from pathlib import PurePosixPath
from typing import Iterator

class ReportValidationError(ValueError):
    """The archive or CSV does not satisfy the minimum UDiFF envelope contract."""

@dataclass(frozen=True, slots=True)
class CSVInspection:
    member_name: str
    headers: tuple[str, ...]
    row_count: int
    empty_row_count: int

@dataclass(frozen=True, slots=True)
class UDiFFTable:
    member_name: str
    headers: tuple[str, ...]
    rows: tuple[dict[str, str], ...]

def _safe_csv_member(info: zipfile.ZipInfo) -> bool:
    name = info.filename
    path = PurePosixPath(name)
    return (
        not info.is_dir()
        and not name.startswith(("/", "\\"))
        and ".." not in path.parts
        and "\\" not in name
        and name.lower().endswith(".csv")
    )

def inspect_udiff_zip(
    archive_bytes: bytes,
    *,
    max_archive_bytes: int = 100 * 1024 * 1024,
    max_uncompressed_bytes: int = 500 * 1024 * 1024,
    max_members: int = 10,
) -> CSVInspection:
    """Validate ZIP envelope and CSV row widths; do not coerce ISO fields."""
    if not archive_bytes:
        raise ReportValidationError("empty archive")
    if len(archive_bytes) > max_archive_bytes:
        raise ReportValidationError("archive exceeds configured size limit")
    try:
        archive = zipfile.ZipFile(io.BytesIO(archive_bytes))
    except (zipfile.BadZipFile, OSError) as exc:
        raise ReportValidationError("invalid ZIP archive") from exc

    with archive:
        infos = archive.infolist()
        if len(infos) > max_members:
            raise ReportValidationError("archive contains too many members")
        if any(info.flag_bits & 0x1 for info in infos):
            raise ReportValidationError("encrypted ZIP members are not supported")
        total_size = sum(info.file_size for info in infos)
        if total_size > max_uncompressed_bytes:
            raise ReportValidationError("uncompressed archive exceeds configured size limit")
        csv_members = [info for info in infos if _safe_csv_member(info)]
        if len(csv_members) != 1:
            raise ReportValidationError(f"expected exactly one safe CSV member, found {len(csv_members)}")
        info = csv_members[0]
        if info.file_size == 0:
            raise ReportValidationError("CSV member is empty")
        with archive.open(info, "r") as raw:
            try:
                text = io.TextIOWrapper(raw, encoding="utf-8-sig", newline="")
                reader = csv.reader(text, strict=True)
                headers_list = next(reader, None)
                if not headers_list:
                    raise ReportValidationError("CSV header row is missing")
                headers = tuple(value.strip() for value in headers_list)
                if any(not value for value in headers):
                    raise ReportValidationError("CSV contains an empty header")
                if len(set(headers)) != len(headers):
                    raise ReportValidationError("CSV contains duplicate headers")
                row_count = 0
                empty_row_count = 0
                for line_number, row in enumerate(reader, start=2):
                    if not row or all(not cell.strip() for cell in row):
                        empty_row_count += 1
                        continue
                    if len(row) != len(headers):
                        raise ReportValidationError(
                            f"CSV row {line_number} has {len(row)} fields; expected {len(headers)}"
                        )
                    row_count += 1
                return CSVInspection(info.filename, headers, row_count, empty_row_count)
            except (csv.Error, UnicodeDecodeError) as exc:
                raise ReportValidationError(f"invalid CSV encoding or syntax: {exc}") from exc

def read_udiff_zip(
    archive_bytes: bytes,
    *,
    max_archive_bytes: int = 100 * 1024 * 1024,
    max_uncompressed_bytes: int = 500 * 1024 * 1024,
) -> UDiFFTable:
    """Read a validated UDiFF CSV as strings, preserving ISO field values."""
    inspection = inspect_udiff_zip(
        archive_bytes,
        max_archive_bytes=max_archive_bytes,
        max_uncompressed_bytes=max_uncompressed_bytes,
    )
    with zipfile.ZipFile(io.BytesIO(archive_bytes)) as archive:
        with archive.open(inspection.member_name, "r") as raw:
            text = io.TextIOWrapper(raw, encoding="utf-8-sig", newline="")
            reader = csv.reader(text, strict=True)
            next(reader)  # Header already validated and normalized by inspection.
            rows = tuple(
                dict(zip(inspection.headers, row, strict=True))
                for row in reader
                if row and any(cell.strip() for cell in row)
            )
    return UDiFFTable(inspection.member_name, inspection.headers, rows)
