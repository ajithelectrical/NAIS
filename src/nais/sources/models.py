"""Canonical source metadata models; source payloads remain source-specific."""
from __future__ import annotations
from dataclasses import dataclass
from datetime import date, datetime
from enum import StrEnum

class SourceName(StrEnum):
    NSE = "nse"
    FYERS = "fyers"
    SHAHI = "shahi"

class ReportKind(StrEnum):
    EQUITY_BHAVCOPY = "equity_bhavcopy"
    FO_BHAVCOPY = "fo_bhavcopy"
    FO_OPEN_INTEREST = "fo_open_interest"
    FO_PARTICIPANT_OI = "fo_participant_oi"
    FO_VOLUME = "fo_volume"

@dataclass(frozen=True, slots=True)
class ReportCandidate:
    source: SourceName
    report_kind: ReportKind
    exchange_date: date
    url: str
    filename: str
    discovered_at: datetime
    media_type: str | None = None

    def __post_init__(self) -> None:
        if not self.url.startswith(("https://", "http://")):
            raise ValueError("report URL must be HTTP(S)")
        if not self.filename or "/" in self.filename or "\\" in self.filename:
            raise ValueError("filename must be a simple filename")
        if self.discovered_at.tzinfo is None:
            raise ValueError("discovered_at must be timezone-aware")
