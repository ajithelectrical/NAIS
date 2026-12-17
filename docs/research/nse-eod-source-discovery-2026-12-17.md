# NSE EOD Source Discovery — 2026-12-17

**Status:** Catalogue discovery completed; downloadable bytes and current schema remain unverified.

## Official catalogue entry points
- Capital Market reports: https://www.nseindia.com/all-reports
- Derivatives reports: https://www.nseindia.com/all-reports-derivatives

## Reports selected for NAIS
| NAIS purpose | NSE catalogue report | Initial use |
|---|---|---|
| Nifty Spot / cash-market context | CM-UDiFF Common Bhavcopy Final (ZIP) | Daily CM instrument records |
| Nifty index close / OHLC | Daily Snapshot (CSV), e.g. `ind_close_all_03122026.csv` | Separate index-level daily snapshot; validate exact fields and Nifty 50 row identity |
| Nifty Futures and Options | F&O-UDiFF Common Bhavcopy Final (ZIP) | Contract-level daily OHLC, volume and OI fields, subject to schema inspection |
| Participant positioning context | F&O-Participant wise Open Interest (CSV) | Aggregate participant-category OI; not individual client positioning |
| Participant activity context | F&O-Participant wise Trading Volumes (CSV) | Aggregate participant-category activity |
| Settlement reference | F&O-Daily Settlement Prices (CSV) | Daily settlement reference |
| Contract identity | F&O-MII Contract File (NSE Exclusive, GZ) | Contract master and instrument mapping |

## Verified filename evidence
The official NSE catalogue displayed these examples:
- `BhavCopy_NSE_CM_0_0_0_20261203_F_0000.csv.zip`
- `BhavCopy_NSE_FO_0_0_0_20261203_F_0000.csv.zip`
- `FNO_BC03122026.DAT`
- `NSE_FO_contract_03122026.csv.gz`
- `fao_participant_oi_03122026.csv`
- `fao_participant_vol_03122026.csv`
- `FOSett_prce_03122026.csv`
- `ind_close_all_03122026.csv`

The UDiFF final ZIP filename pattern is represented in `src/nais/sources/nse/catalog.py`. Reports whose filenames vary by date and report generation are intentionally resolved from the live catalogue, not guessed.

## Format-transition status
NSE Circular 48/2026 (18 June 2026) introduced .DAT Bhavcopy dissemination and planned discontinuation of older .MS/.MD modes. Circular 71/2026 (30 October 2026) revised dates; Circular NSE/MSD/77581 (24 November 2026) then deferred the changes until further notice. NAIS must therefore discover the currently available report from the official catalogue at runtime and must not assume the proposed discontinuation is in force.

The current catalogue still lists both UDiFF Common Bhavcopy Final ZIP reports and DAT Bhavcopy files. Legacy Bhavcopy CSV entries are explicitly marked discontinued in favour of UDiFF.

## Important scope interpretation
- The CM UDiFF report is the cash-market source candidate. The Nifty index close series may require a distinct index report; do not assume an equity instrument row represents the index.
- The FO UDiFF report is the main daily contract dataset for Nifty futures and options.
- Participant-wise OI/volume reports are category aggregates. They do not disclose individual client positions or establish institutional intent.
- Daily EOD reports do not provide intraday tick history or 5-minute candles.

## UDiFF implementation references
The official NSE Forms & Formats page publishes UDiFF guidance and catalogue versions 1.0 through 4.0, plus a Bhavcopy format workbook and sample test archive. The page identifies the Bhavcopy format workbook and sample test file as common references for CM, FO, CD and COM segments. These are the primary schema authority for implementation; the daily report parser must be versioned against the relevant catalogue and format workbook.

Direct retrieval of the NSE archive sample and workbook was attempted from the current execution environment but failed. They have not been inspected locally. Do not mark any schema as verified until those files are retrieved and inspected.

## Implementation constraints / unresolved checks
1. The web research environment exposed catalogue names and sample filenames but did not provide downloadable bytes to this runtime. No raw NSE artifact has yet been downloaded or parsed.
2. The report page's live link resolution and request requirements must be implemented and smoke-tested from the target Windows/Python 3.12 runtime.
3. Inspect a real CM and FO UDiFF ZIP before defining columns, numeric types, null sentinels, row uniqueness or instrument filters.
4. Inspect the official `New Bhavcopy Format readme.xlsx` before finalizing schema contracts.
5. The catalogue exposes a separate `Daily Snapshot (csv)` report with a sample filename `ind_close_all_03122026.csv`; inspect its live download and confirm the NIFTY 50 index row and fields.
6. Confirm permitted storage, reuse and redistribution terms before exposing any downloaded report through a public service.

## Source references
- NSE Capital Market reports: https://www.nseindia.com/all-reports
- NSE Derivatives reports: https://www.nseindia.com/all-reports-derivatives
- NSE Circular 48/2026: https://nsearchives.nseindia.com/content/circulars/MSD74764.pdf
- NSE Circular 71/2026: https://nsearchives.nseindia.in/content/circulars/MSD77208.pdf
- NSE deferment circular NSE/MSD/77581: https://nsearchives.nseindia.com/content/circulars/MSD77581.pdf


## Official UDiFF catalogue verification update — 2026-12-17

A fresh review of the official NSE Forms & Formats page confirms that NSE publishes:
- UDiFF guidance and catalogue versions 1.0, 2.0, 3.0 and 4.0;
- a common Bhavcopy file-format document;
- sample test files for the Bhavcopy report across CM, FO, CD and COM segments.

The page was updated 30 June 2026 according to its displayed update note. This verifies the existence and official location of the format authority, but it does **not** verify the exact field schema in the downloadable files. The workbook and sample archive bytes still need to be obtained and inspected before any parser field mapping is approved.

The current NSE reports page also visibly lists both CM-UDiFF Common Bhavcopy Final and the corresponding FO UDiFF report, alongside a DAT Bhavcopy report. Legacy CM CSV Bhavcopy entries are explicitly labelled discontinued in favour of UDiFF. The implementation should therefore resolve the live report item by its catalogue display name and actual link rather than assuming one format or filename forever.

### Fresh official web evidence
- Forms & Formats / UDiFF catalogue and samples: https://www.nseindia.in/static/resources/forms-formats-members
- Current CM reports catalogue: https://www.nseindia.in/all-reports/
- NSE Circular 48/2026 on DAT dissemination and proposed legacy-format changes: https://nsearchives.nseindia.com/content/circulars/MSD74764.pdf

**Evidence boundary:** This update is a catalogue-level verification only. No claim is made that CM/FO UDiFF field names, types, null conventions, uniqueness keys or business semantics have been validated against downloaded official sample bytes.
