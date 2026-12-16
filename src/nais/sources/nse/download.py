"""Bounded, auditable HTTP capture for official NSE report artifacts."""
from __future__ import annotations

import hashlib
import os
import tempfile
import time
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import Request, urlopen

from nais.provenance import ArtifactProvenance

ALLOWED_HOSTS = frozenset({"nseindia.com", "www.nseindia.com", "nseindia.in", "www.nseindia.in", "nsearchives.nseindia.com"})

class DownloadError(RuntimeError):
    """A report could not be safely retrieved or stored."""

@dataclass(frozen=True, slots=True)
class DownloadResult:
    provenance: ArtifactProvenance
    media_type: str | None
    idempotent_reuse: bool

Fetcher = Callable[[str, float, int], tuple[bytes, str | None]]

def _urllib_fetch(url: str, timeout: float, max_bytes: int) -> tuple[bytes, str | None]:
    request = Request(url, headers={"User-Agent": "NAIS/0.1 (EOD research collector)", "Accept": "*/*"})
    with urlopen(request, timeout=timeout) as response:
        final_host = (urlparse(response.geturl()).hostname or "").lower()
        if not _host_allowed(final_host):
            raise DownloadError(f"redirected to non-allowlisted host: {final_host}")
        status = getattr(response, "status", 200)
        if status != 200:
            raise DownloadError(f"unexpected HTTP status: {status}")
        body = response.read(max_bytes + 1)
        if len(body) > max_bytes:
            raise DownloadError(f"response exceeds configured limit ({max_bytes} bytes)")
        return body, response.headers.get("Content-Type")

def _host_allowed(host: str) -> bool:
    return any(host == allowed or host.endswith("." + allowed) for allowed in ALLOWED_HOSTS)

def download_report(
    url: str,
    destination: Path,
    *,
    timeout: float = 20.0,
    max_bytes: int = 50 * 1024 * 1024,
    retries: int = 2,
    fetcher: Fetcher = _urllib_fetch,
) -> DownloadResult:
    """Download a report atomically, retaining a SHA-256 provenance record.

    Existing identical content is reused. Different existing content is never
    overwritten. Only HTTPS URLs on the NSE allowlist are accepted.
    """
    parsed = urlparse(url)
    host = (parsed.hostname or "").lower()
    if parsed.scheme != "https" or not _host_allowed(host):
        raise DownloadError("URL must use HTTPS and an allowlisted NSE host")
    if timeout <= 0 or max_bytes <= 0 or retries < 0:
        raise ValueError("timeout/max_bytes must be positive and retries non-negative")

    destination = Path(destination)
    destination.parent.mkdir(parents=True, exist_ok=True)
    last_error: Exception | None = None
    body: bytes | None = None
    media_type: str | None = None
    for attempt in range(retries + 1):
        try:
            body, media_type = fetcher(url, timeout, max_bytes)
            if not body:
                raise DownloadError("empty report response")
            if len(body) > max_bytes:
                raise DownloadError(f"response exceeds configured limit ({max_bytes} bytes)")
            break
        except (HTTPError, URLError, TimeoutError, OSError, DownloadError) as exc:
            last_error = exc
            if attempt < retries:
                time.sleep(min(0.25 * (2 ** attempt), 2.0))
    else:
        raise DownloadError(f"report download failed after {retries + 1} attempt(s): {last_error}") from last_error

    assert body is not None
    digest = hashlib.sha256(body).hexdigest()
    if destination.exists():
        existing_hash = hashlib.sha256()
        with destination.open("rb") as existing_file:
            for chunk in iter(lambda: existing_file.read(1024 * 1024), b""):
                existing_hash.update(chunk)
        existing_digest = existing_hash.hexdigest()
        if existing_digest != digest:
            raise DownloadError(f"refusing to overwrite different existing artifact: {destination}")
        return DownloadResult(
            ArtifactProvenance("nse", url, datetime.now(timezone.utc), digest, len(body), destination),
            media_type, True,
        )

    temp_name: str | None = None
    try:
        with tempfile.NamedTemporaryFile("wb", dir=destination.parent, prefix=f".{destination.name}.", suffix=".part", delete=False) as temp:
            temp_name = temp.name
            temp.write(body)
            temp.flush()
            os.fsync(temp.fileno())
        # Hard-link creation is atomic and fails if another writer created the target.
        # Both paths are in the same directory/filesystem by construction.
        try:
            os.link(temp_name, destination)
        except FileExistsError as exc:
            raise DownloadError(f"destination appeared during download: {destination}") from exc
        os.unlink(temp_name)
        temp_name = None
    finally:
        if temp_name is not None:
            try:
                os.unlink(temp_name)
            except FileNotFoundError:
                pass

    return DownloadResult(
        ArtifactProvenance("nse", url, datetime.now(timezone.utc), digest, len(body), destination),
        media_type, False,
    )
