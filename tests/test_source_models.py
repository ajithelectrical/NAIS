from datetime import date, datetime, timezone
import pytest
from nais.sources.models import ReportCandidate, ReportKind, SourceName

def test_report_candidate_requires_http_url_and_timezone():
    candidate = ReportCandidate(
        source=SourceName.NSE, report_kind=ReportKind.FO_BHAVCOPY,
        exchange_date=date(2026, 12, 15), url="https://example.com/report.csv",
        filename="report.csv", discovered_at=datetime.now(timezone.utc),
        media_type="text/csv",
    )
    assert candidate.source == SourceName.NSE
    with pytest.raises(ValueError, match="HTTP"):
        ReportCandidate(
            source=SourceName.NSE, report_kind=ReportKind.FO_BHAVCOPY,
            exchange_date=date(2026, 12, 15), url="file:///tmp/report.csv",
            filename="report.csv", discovered_at=datetime.now(timezone.utc),
        )
