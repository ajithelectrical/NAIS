"""Source provenance primitives."""
from __future__ import annotations
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

@dataclass(frozen=True, slots=True)
class ArtifactProvenance:
    source: str
    source_url: str
    retrieved_at: datetime
    sha256: str
    byte_count: int
    local_path: Path
    schema_version: str | None = None

    def __post_init__(self) -> None:
        if not self.source.strip():
            raise ValueError("source must be non-empty")
        if self.byte_count < 0:
            raise ValueError("byte_count cannot be negative")
        if len(self.sha256) != 64 or any(c not in "0123456789abcdef" for c in self.sha256.lower()):
            raise ValueError("sha256 must be a 64-character hexadecimal digest")
        if self.retrieved_at.tzinfo is None:
            raise ValueError("retrieved_at must be timezone-aware")
