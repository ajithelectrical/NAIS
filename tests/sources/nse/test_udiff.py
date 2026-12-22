from __future__ import annotations
import io
import zipfile
import pytest

from nais.sources.nse.udiff import (
    ReportValidationError, inspect_udiff_zip, read_udiff_zip,
)

def zipped(name: str, payload: bytes) -> bytes:
    stream = io.BytesIO()
    with zipfile.ZipFile(stream, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr(name, payload)
    return stream.getvalue()

def test_inspect_structurally_valid_csv_preserves_header_and_row_count():
    data = zipped("bhavcopy.csv", b"TradDt,TckrSymb,ClsPric\n2026-12-16,NIFTY,25000.00\n")
    result = inspect_udiff_zip(data)
    assert result.headers == ("TradDt", "TckrSymb", "ClsPric")
    assert result.row_count == 1
    assert result.empty_row_count == 0

def test_read_preserves_all_values_as_strings():
    data = zipped("bhavcopy.csv", b"TradDt,ClsPric\n2026-12-16,25000.00\n")
    result = read_udiff_zip(data)
    assert result.rows == ({"TradDt": "2026-12-16", "ClsPric": "25000.00"},)

def test_rejects_invalid_zip():
    with pytest.raises(ReportValidationError, match="invalid ZIP"):
        inspect_udiff_zip(b"not-a-zip")

def test_requires_exactly_one_csv_member():
    stream = io.BytesIO()
    with zipfile.ZipFile(stream, "w") as archive:
        archive.writestr("one.csv", "a\n1\n")
        archive.writestr("two.csv", "b\n2\n")
    with pytest.raises(ReportValidationError, match="exactly one"):
        inspect_udiff_zip(stream.getvalue())

def test_rejects_path_traversal_csv_member():
    data = zipped("../escape.csv", b"a\n1\n")
    with pytest.raises(ReportValidationError, match="exactly one"):
        inspect_udiff_zip(data)

def test_rejects_duplicate_headers():
    data = zipped("x.csv", b"a,a\n1,2\n")
    with pytest.raises(ReportValidationError, match="duplicate"):
        inspect_udiff_zip(data)

def test_rejects_rows_with_wrong_field_count():
    data = zipped("x.csv", b"a,b\n1,2\n3\n")
    with pytest.raises(ReportValidationError, match="expected 2"):
        inspect_udiff_zip(data)

def test_rejects_empty_archive_and_oversized_input():
    with pytest.raises(ReportValidationError, match="empty archive"):
        inspect_udiff_zip(b"")
    with pytest.raises(ReportValidationError, match="size limit"):
        inspect_udiff_zip(b"1234", max_archive_bytes=3)

def test_empty_lines_are_counted_but_not_treated_as_records():
    data = zipped("x.csv", b"a,b\n1,2\n,\n3,4\n")
    result = inspect_udiff_zip(data)
    assert result.row_count == 2
    assert result.empty_row_count == 1


def test_read_normalizes_headers_consistently_and_skips_blank_rows():
    data = zipped("x.csv", b" a , b \n1,2\n\n,\n3,4\n")
    result = read_udiff_zip(data)
    assert result.headers == ("a", "b")
    assert result.rows == ({"a": "1", "b": "2"}, {"a": "3", "b": "4"})
