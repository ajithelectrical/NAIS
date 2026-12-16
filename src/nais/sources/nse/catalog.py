"""Evidence-based NSE report catalogue identifiers.

This module generates expected report filenames only. It deliberately does
not guess direct download URLs: those must be resolved from the live NSE
catalogue and validated against the returned filename and bytes.
"""
from __future__ import annotations
from dataclasses import dataclass
from datetime import date
from enum import StrEnum

CM_REPORTS_URL = "https://www.nseindia.com/all-reports"
FO_REPORTS_URL = "https://www.nseindia.com/all-reports-derivatives"

class NSEReportId(StrEnum):
    CM_UDIFF_BHAVCOPY = "cm_udiff_bhavcopy_final"
    FO_UDIFF_BHAVCOPY = "fo_udiff_bhavcopy_final"
    FO_PARTICIPANT_OI = "fo_participant_wise_open_interest"
    FO_PARTICIPANT_VOLUME = "fo_participant_wise_trading_volume"
    FO_DAILY_SETTLEMENT = "fo_daily_settlement_prices"
    FO_CONTRACT_MASTER = "fo_mii_contract_file"
    INDEX_DAILY_SNAPSHOT = "index_daily_snapshot"

@dataclass(frozen=True, slots=True)
class NSEReportSpec:
    report_id: NSEReportId
    display_name: str
    catalogue_url: str
    filename_template: str | None
    extension: str | None

    def expected_filename(self, exchange_date: date) -> str | None:
        """Return a documented filename pattern, or None if catalogue-resolved."""
        if self.filename_template is None:
            return None
        return self.filename_template.format(date=exchange_date.strftime("%Y%m%d"))

REPORTS: dict[NSEReportId, NSEReportSpec] = {
    NSEReportId.CM_UDIFF_BHAVCOPY: NSEReportSpec(
        NSEReportId.CM_UDIFF_BHAVCOPY, "CM-UDiFF Common Bhavcopy Final",
        CM_REPORTS_URL, "BhavCopy_NSE_CM_0_0_0_{date}_F_0000.csv.zip", ".zip",
    ),
    NSEReportId.FO_UDIFF_BHAVCOPY: NSEReportSpec(
        NSEReportId.FO_UDIFF_BHAVCOPY, "F&O-UDiFF Common Bhavcopy Final",
        FO_REPORTS_URL, "BhavCopy_NSE_FO_0_0_0_{date}_F_0000.csv.zip", ".zip",
    ),
    NSEReportId.FO_PARTICIPANT_OI: NSEReportSpec(
        NSEReportId.FO_PARTICIPANT_OI, "F&O-Participant wise Open Interest",
        FO_REPORTS_URL, None, ".csv",
    ),
    NSEReportId.FO_PARTICIPANT_VOLUME: NSEReportSpec(
        NSEReportId.FO_PARTICIPANT_VOLUME, "F&O-Participant wise Trading Volumes",
        FO_REPORTS_URL, None, ".csv",
    ),
    NSEReportId.FO_DAILY_SETTLEMENT: NSEReportSpec(
        NSEReportId.FO_DAILY_SETTLEMENT, "F&O-Daily Settlement Prices",
        FO_REPORTS_URL, None, ".csv",
    ),
    NSEReportId.FO_CONTRACT_MASTER: NSEReportSpec(
        NSEReportId.FO_CONTRACT_MASTER, "F&O-MII Contract File (NSE Exclusive)",
        FO_REPORTS_URL, None, ".csv.gz",
    ),
    NSEReportId.INDEX_DAILY_SNAPSHOT: NSEReportSpec(
        NSEReportId.INDEX_DAILY_SNAPSHOT, "Daily Snapshot (Indices)",
        CM_REPORTS_URL, None, ".csv",
    ),
}

def get_report_spec(report_id: NSEReportId) -> NSEReportSpec:
    """Return the immutable catalogue specification for a known report."""
    return REPORTS[report_id]
