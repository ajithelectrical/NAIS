from datetime import date
from nais.sources.nse.catalog import (
    CM_REPORTS_URL, FO_REPORTS_URL, NSEReportId, get_report_spec,
)

def test_fo_udiff_filename_uses_exchange_date():
    spec = get_report_spec(NSEReportId.FO_UDIFF_BHAVCOPY)
    assert spec.expected_filename(date(2026, 12, 3)) == (
        "BhavCopy_NSE_FO_0_0_0_20261203_F_0000.csv.zip"
    )
    assert spec.catalogue_url == FO_REPORTS_URL

def test_cm_udiff_filename_uses_exchange_date():
    spec = get_report_spec(NSEReportId.CM_UDIFF_BHAVCOPY)
    assert spec.expected_filename(date(2026, 12, 3)) == (
        "BhavCopy_NSE_CM_0_0_0_20261203_F_0000.csv.zip"
    )
    assert spec.catalogue_url == CM_REPORTS_URL

def test_variable_filename_reports_must_be_resolved_from_catalogue():
    for report_id in (
        NSEReportId.FO_PARTICIPANT_OI,
        NSEReportId.FO_PARTICIPANT_VOLUME,
        NSEReportId.FO_DAILY_SETTLEMENT,
        NSEReportId.FO_CONTRACT_MASTER,
        NSEReportId.INDEX_DAILY_SNAPSHOT,
    ):
        assert get_report_spec(report_id).expected_filename(date(2026, 12, 3)) is None
