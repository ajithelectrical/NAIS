from datetime import datetime, timezone
from pathlib import Path
import pytest
from nais.provenance import ArtifactProvenance

def test_valid_provenance_is_accepted():
    item = ArtifactProvenance(
        source="nse", source_url="https://example.com/report.csv",
        retrieved_at=datetime.now(timezone.utc), sha256="a" * 64,
        byte_count=123, local_path=Path("data/raw/report.csv"),
    )
    assert item.byte_count == 123

def test_naive_timestamp_is_rejected():
    with pytest.raises(ValueError, match="timezone-aware"):
        ArtifactProvenance(
            source="nse", source_url="https://example.com/report.csv",
            retrieved_at=datetime(2026, 12, 16), sha256="a" * 64,
            byte_count=123, local_path=Path("report.csv"),
        )

def test_invalid_checksum_is_rejected():
    with pytest.raises(ValueError, match="64-character"):
        ArtifactProvenance(
            source="nse", source_url="https://example.com/report.csv",
            retrieved_at=datetime.now(timezone.utc), sha256="not-a-hash",
            byte_count=123, local_path=Path("report.csv"),
        )
