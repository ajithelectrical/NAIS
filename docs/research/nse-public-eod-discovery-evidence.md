# NSE Public EOD Report Discovery — Evidence Note

**Reviewed:** 2026-12-20  
**Status:** Research evidence only; no production discovery adapter authorized by this note.

## Official public report surfaces

1. NSE's [Capital Market / All Reports page](https://www.nseindia.com/all-reports) lists **CM-UDiFF Common Bhavcopy Final (zip)**. It also marks the older CM Bhavcopy CSV and CM Common Bhavcopy CSV as discontinued from 8 July 2024.
2. NSE's [Derivatives / All Reports page](https://www.nseindia.com/all-reports-derivatives) lists **F&O-UDiFF Common Bhavcopy Final (zip)**. Older derivatives Bhavcopy CSV formats are marked discontinued from 8 July 2024.
3. NSE's [Forms & Formats — Members page](https://www.nseindia.com/static/resources/forms-formats-members) describes UDiFF as the Unified Distilled File Formats standard. Its page, marked updated 18 December 2026 in the current retrieval, lists UDiFF guidance document Version 1.0 and UDiFF catalogue versions 1.0 through 5.0, and separate Trade File and Bhavcopy File format/test-report resources for CM, FO, CD and COM. The Bhavcopy test-report resource is listed as 90 KB. The page also lists the 22 May 2024 standardization circular (NSE/MSD/62142).
4. NSE circular [NSE/MSD/59875 dated 21 December 2023](https://nsearchives.nseindia.com/content/circulars/MSD59875.pdf) explicitly states that the SEBI UDiFF guidance document, UDiFF trade/Bhavcopy formats and sample test files were made available under the UDiFF tab on the NSE Forms & Formats page. This confirms the official provenance of the listed resource family, but does not replace direct inspection of the current files.
5. NSE circular [NSE/MSD/74764 dated 18 June 2026](https://nsearchives.nseindia.com/content/circulars/MSD74764.pdf) describes phased availability of segment Bhavcopy .DAT files on Extranet. Its original 12 October 2026 discontinuation date for legacy .MS/.MD dissemination was subsequently revised; see the 30 October 2026 update below. This is a distinct dissemination mode and must not be conflated with public UDiFF ZIP reports.
6. NSE's indexed public report catalogue also lists a **Bhavcopy File (DAT)** entry. The current NAIS first-slice scope remains the public CM and FO UDiFF ZIP categories; no Extranet authentication or .DAT integration is authorized by this note.

## Initial format-evidence findings (18 December 2026)

- The official NSE Forms & Formats page confirms that the initial indexed observation recorded catalogue versions through 4.0; the updated 20 December inspection below records Version 5.0, and that Bhavcopy format/test-report resources are listed for both CM and FO.
- The page presents CM and FO as segment entries in the same Bhavcopy resource table. This establishes that official resources exist, but the indexed page text alone does not prove the exact segment-specific field differences or that one sample file can substitute for the other.
- This run could retrieve the official page's indexed text, but the page itself was not accessible to the browser open operation. The linked catalogue workbook, Bhavcopy format workbook and test-report archive were therefore **not downloaded or inspected** in that run.
- Accordingly, no field names, types, nullability, key constraints, timestamp rules, or canonical OHLCV mappings are asserted here. The existing synthetic ZIP fixtures remain structural test fixtures only, not official schema evidence.
- The official report catalogue and the member-facing format resources serve different purposes: report-category listing does not by itself define a public programmatic discovery API.

## Engineering conclusions

- Keep initial public EOD discovery limited to official CM and FO UDiFF Bhavcopy report categories unless the approved roadmap expands it.
- Treat CM and FO as separate report identities. Do not infer identical payload schemas, filename rules, or field semantics.
- Do not implement an adapter against an undocumented endpoint merely because a third-party package or browser inspection suggests one.
- Do not infer a programmatic date-selection contract, pagination behaviour, historical availability window or supported rate limits from the catalogue's user interface.
- The current capture pipeline accepts an explicit report URL and report identity. It does not yet discover report candidates from NSE pages.

## Next verification gates

1. Retrieve and inspect the current official UDiFF guidance document, catalogue and CM/FO Bhavcopy test-report resources individually; record exact versions, file hashes and relevant schema sections.
2. Verify whether the test-report resource supplies separate CM and FO payloads or a combined archive with distinguishable segment samples.
3. Inspect the public catalogue's bounded, read-only link metadata and determine whether an official, reproducible date-selection/download contract exists. Do not bypass authentication or use high-volume probing.
4. Verify how missing/non-trading-day reports are represented.
5. Create sanitized, segment-specific fixtures only from official samples where redistribution/use permits; otherwise create derived synthetic fixtures with documented provenance and no exchange market data.
6. Add deterministic discovery tests for date filtering, missing reports, duplicate links, unknown report types and URL host validation before enabling unattended retrieval.

## Explicit non-goals

This evidence note does not authorize broker feeds, authenticated Extranet access, live market-data collection, canonical OHLCV mapping, analytics engines, or changes to Quarter Theory / Virgin / VWAP methodology. No credentials or market-data payloads are included.

## Prior public-page observation (17 December 2026)

A prior indexed retrieval showed a dated CM report group for 29 October 2026, including a displayed filename `BhavCopy_NSE_CM_0_0_0_20261029_F_0000.csv.zip`. The derivatives page showed other segment groups and the F&O UDiFF category, but the excerpt did not expose a dated FO link. A direct page-open attempt then returned a regional service-unavailable response. These observations do not establish a reusable URL template or request contract.

**Decision:** continue format-document inspection before schema implementation. Keep automated public-page discovery blocked until a reproducible, supportable date/link contract is established.


## Follow-up official-source verification (19 December 2026)

- The NSE Forms & Formats page was directly retrievable in this review. Its visible resource table links the UDiFF guidance document v1.0, catalogue versions 1.0–5.0, one Bhavcopy file-format workbook (35 KB), and a Bhavcopy test-file ZIP (90 KB). The table lists CM, FO, CD and COM as segment rows under those shared resource links. It does not, by itself, prove that the archive contains separate segment payloads.
- The page's current footer states Updated on 18/12/2026; it also lists circular NSE/MSD/62142 dated 22 May 2024. Exact linked resource URLs were exposed by the page, but attempts to retrieve the workbook and ZIP through the available document-fetch channel failed. Their contents, versions and checksums therefore remain unverified.
- NSE circular [NSE/MSD/77208 dated 30 October 2026](https://nsearchives.nseindia.in/content/circulars/MSD77208.pdf) is a later update to the EOD dissemination changes. It revises the discontinuation date for the relevant legacy Extranet Bhavcopy modes and NNF API broadcasts to **9 January 2027** (page 2, lines 33–40 and 72–80 in the published PDF). It also lists legacy file nomenclature and paths on page 2. This supersedes the earlier 12 October 2026 date stated in NSE/MSD/74764 for those modes. It does not change the distinct public UDiFF ZIP category or establish a public automated discovery API.
- NSDL's UDiFF page separately advertises a UDiFF catalogue and sample-files package dated **30 November 2026** (33,893 KB). This is a potentially useful cross-check lead, but it is not a substitute for NSE's own current CM/FO format evidence. The package was not downloaded or inspected in this run.

### Corrected interpretation

The earlier 12 October 2026 discontinuation statement must not be treated as an effective completed transition: NSE/MSD/77208 subsequently revised the legacy dissemination discontinuation date to 9 January 2027. NAIS remains scoped to public CM and FO UDiFF ZIP reports. No Extranet, .DAT, .MS/.MD, or NNF broadcast adapter is authorized by this research note.

### Remaining evidence gate

Directly retrieve the NSE-linked Bhavcopy format workbook and test ZIP through an accessible official channel, inspect archive contents without redistributing market data, identify whether the sample reports are segment-distinguishable, and record checksums plus permitted-use constraints. Until then, do not implement schema-specific CM/FO parsing from assumed headers.


## Follow-up public catalogue and resource observation (20 December 2026)

- Fresh indexed retrieval of NSE's official CM All Reports page exposed **CM-UDiFF Common Bhavcopy Final (zip)** with the displayed file `BhavCopy_NSE_CM_0_0_0_20261217_F_0000.csv.zip`.
- Fresh indexed retrieval of NSE's official derivatives All Reports page exposed **F&O-UDiFF Common Bhavcopy Final (zip)** with the displayed file `BhavCopy_NSE_FO_0_0_0_20261217_F_0000.csv.zip`.
- Direct inspection of the NSE Forms & Formats page shows **UDiFF guidance document Version 1.0** and **UDiFF Catalogue Version 5.0 (112 KB)**, as well as catalogue versions 1.0–4.0. Version 5.0 is the catalogue, not the guidance document. The current page footer says Updated on 18/12/2026.
- The page lists a shared Bhavcopy file-format workbook (35 KB) and a Bhavcopy test-file ZIP (90 KB) for CM, FO, CD, COM and EGR rows. The Bhavcopy ZIP is distinct from the Trade File test ZIP (102 KB). The shared table alone does not establish that the archive contains separate per-segment payloads.
- The official linked resources are exposed at `https://nsearchives.nseindia.in/web/mediaattachment/2026-12/Annexure_B_UDiFF_Catalogue_Ver5.0_Final_changes_20261218154746.xlsx`, `https://nsearchives.nseindia.in/web/mediaattachment/2026-06/UDiFF_trade_and_Bhavcopy_file_formats_20260630115803.xlsx`, and `https://nsearchives.nseindia.in/web/mediaattachment/2026-12/Bhavcopy_20261218154925.zip`. The browser document-fetch channel rejected these binary resources; their contents and checksums remain unverified.
- The catalogue snippets show dated report names for both CM and FO for 17 December 2026. This establishes visible dated listings but not the underlying HTTP request contract, pagination, date selection, missing-day semantics, or historical availability window.
- NSE circular NSE/MSD/77208 dated 30 October 2026 remains the latest located official revision for the separate legacy Extranet/.MS/.MD/NNF dissemination transition: its revised discontinuation date is 9 January 2027. This does not alter NAIS's approved public UDiFF ZIP scope.

### Updated decision

The immediate format-research target is the **UDiFF Catalogue Version 5.0**, not a guidance document v5.0. Retrieve and inspect it alongside the current Bhavcopy format workbook and 90 KB Bhavcopy test ZIP before schema-specific parsing. Preserve CM and FO dated catalogue observations as evidence only; do not derive URL templates or unattended discovery behaviour from displayed filenames. No live market data was downloaded or committed in this review.
