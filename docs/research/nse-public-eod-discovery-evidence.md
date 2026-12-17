# NSE Public EOD Report Discovery — Evidence Note

**Reviewed:** 2026-12-17  
**Status:** Research evidence only; no production discovery adapter authorized by this note.

## Official public report surfaces

1. NSE's [Capital Market / All Reports page](https://www.nseindia.com/all-reports) lists **CM-UDiFF Common Bhavcopy Final (zip)**. The same page explicitly marks the older CM Bhavcopy CSV and CM Common Bhavcopy CSV as discontinued from 8 July 2024 and directs users to the UDiFF ZIP report.
2. NSE's [Derivatives / All Reports page](https://www.nseindia.com/all-reports-derivatives) lists **F&O-UDiFF Common Bhavcopy Final (zip)**. The older F&O Bhavcopy CSV and F&O Common Bhavcopy CSV are likewise marked discontinued from 8 July 2024.
3. NSE's [Forms & Formats — Members page](https://www.nseindia.com/static/resources/forms-formats-members) lists UDiFF Bhavcopy file categories and segment coverage (CM/COM and FO/CD), and references the 22 May 2024 standardization circular. This is useful format context, but it is a member-facing forms page and does not define a public report-discovery API.
4. NSE circular [NSE/MSD/74764 dated 18 June 2026](https://nsearchives.nseindia.com/content/circulars/MSD74764.pdf) describes phased availability of segment Bhavcopy .DAT files on Extranet and says .MS/.MD dissemination and broadcasts are to be discontinued from 12 October 2026. It identifies website report pages as the website display locations. This is a separate dissemination channel and must not be conflated with the UDiFF ZIP report listing.

## Engineering conclusions

- Keep the initial public EOD discovery scope explicitly limited to the official CM and FO UDiFF Bhavcopy report categories unless the approved roadmap expands it.
- Treat CM and FO as separate report identities. Do not infer that their ZIP payloads share identical schemas or filenames.
- The public pages are dynamic report catalogues. Their visible listing establishes report category availability, but the reviewed official material does **not** specify a stable anonymous JSON endpoint, response schema, pagination contract, date-selection contract, or supported rate limits for programmatic discovery.
- Do not implement an adapter against an undocumented endpoint merely because a third-party package or browser inspection suggests one. Such material may be used as a lead for further verification, not as an official API contract.
- The official pages expose historical report selection in the UI, but the exact programmatic retrieval contract and historical availability window remain unverified.
- The current capture pipeline accepts an explicit report URL and report identity. It does not yet discover report candidates from NSE pages, and its synthetic ZIP fixtures are not official NSE sample files.

## Next verification gates

1. Obtain an official NSE-supported discovery interface/contract or complete a carefully bounded, read-only review of the public report page's current link metadata, with no authentication bypass or undocumented high-volume access.
2. Verify how the page selects the requested exchange date and how missing/non-trading-day reports are represented.
3. Capture sanitized official-page fixtures for CM and FO separately; never commit downloaded market data unless redistribution rights are confirmed.
4. Obtain official CM and FO UDiFF sample/schema evidence before field-level parsing or canonical market-bar mapping.
5. Add deterministic discovery tests for date filtering, missing reports, duplicate links, unknown report types, and URL host validation before enabling unattended retrieval.

## Explicit non-goals

This evidence note does not authorize broker feeds, authenticated Extranet access, live market-data collection, canonical OHLCV mapping, analytics engines, or changes to Quarter Theory / Virgin / VWAP methodology. No credentials or market-data payloads are included.

## Follow-up public-page observation (17 December 2026)

A fresh indexed retrieval of NSE's public pages returned the following additional observations:

- The CM catalogue retrieval showed a dated report group for **29 October 2026**, including a file displayed as `BhavCopy_NSE_CM_0_0_0_20261029_F_0000.csv.zip`.
- The derivatives catalogue retrieval showed dated UDiFF report groups for other segments (including COM and CD) and continues to list **F&O-UDiFF Common Bhavcopy Final (zip)** as a selectable report category. The retrieved excerpt did not expose a dated FO download link.
- These indexed results confirm that dated UDiFF file links are rendered in the public report catalogue, but they do not reveal the underlying request contract, supported query parameters, or a stable programmatic date-selection interface.
- A direct page-open attempt from this environment returned a regional service-unavailable message. Therefore, the live page HTML, link targets, and request sequence could not be independently inspected in this run.

Sources checked: [NSE CM All Reports](https://www.nseindia.in/all-reports), [NSE Derivatives All Reports](https://nseindia.in/all-reports-derivatives), and [NSE circular NSE/MSD/74764](https://nsearchives.nseindia.com/content/circulars/MSD74764.pdf).

**Decision:** keep automated discovery blocked pending a reproducible, officially supportable link/date contract. Do not derive URL templates from one indexed filename, and do not treat search-engine indexed text as a substitute for official API documentation.
