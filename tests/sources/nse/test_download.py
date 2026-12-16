from pathlib import Path
import hashlib
import pytest

from nais.sources.nse.download import DownloadError, download_report

URL = "https://nsearchives.nseindia.com/reports/sample.zip"

def test_download_writes_atomically_and_records_provenance(tmp_path: Path):
    payload = b"sample-report-bytes"
    result = download_report(URL, tmp_path / "raw" / "sample.zip",
        fetcher=lambda url, timeout, limit: (payload, "application/zip"))
    assert result.provenance.local_path.read_bytes() == payload
    assert result.provenance.sha256 == hashlib.sha256(payload).hexdigest()
    assert result.provenance.byte_count == len(payload)
    assert result.media_type == "application/zip"
    assert result.idempotent_reuse is False
    assert not list((tmp_path / "raw").glob("*.part"))

def test_identical_existing_artifact_is_reused(tmp_path: Path):
    target = tmp_path / "sample.zip"
    target.write_bytes(b"same")
    result = download_report(URL, target, fetcher=lambda *_: (b"same", None))
    assert result.idempotent_reuse is True

def test_different_existing_artifact_is_never_overwritten(tmp_path: Path):
    target = tmp_path / "sample.zip"
    target.write_bytes(b"original")
    with pytest.raises(DownloadError, match="refusing to overwrite"):
        download_report(URL, target, fetcher=lambda *_: (b"replacement", None))
    assert target.read_bytes() == b"original"

def test_rejects_non_nse_and_non_https_urls(tmp_path: Path):
    for url in ("http://nsearchives.nseindia.com/a.zip", "https://example.com/a.zip"):
        with pytest.raises(DownloadError, match="HTTPS"):
            download_report(url, tmp_path / "a.zip", fetcher=lambda *_: (b"x", None))

def test_empty_response_is_rejected(tmp_path: Path):
    with pytest.raises(DownloadError, match="empty"):
        download_report(URL, tmp_path / "a.zip", retries=0, fetcher=lambda *_: (b"", None))

def test_oversized_response_is_rejected(tmp_path: Path):
    with pytest.raises(DownloadError, match="exceeds"):
        download_report(URL, tmp_path / "a.zip", max_bytes=3, retries=0,
                        fetcher=lambda *_: (b"1234", None))

def test_transient_failure_retries(tmp_path: Path):
    calls = {"n": 0}
    def flaky(*_):
        calls["n"] += 1
        if calls["n"] == 1:
            raise TimeoutError("temporary")
        return b"ok", "application/octet-stream"
    result = download_report(URL, tmp_path / "ok.bin", retries=1, fetcher=flaky)
    assert calls["n"] == 2
    assert result.provenance.byte_count == 2
