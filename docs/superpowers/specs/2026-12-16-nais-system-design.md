# NAIS System Design

**Date:** 2026-12-16  
**Status:** Initial baseline. Methodology-specific rules must be verified before analytical engines are implemented.

## Intent
NAIS is an analytical market-intelligence platform for Nifty Spot, Nifty Futures and Nifty Options. It collects and validates market data, calculates reproducible market metrics, qualifies deterministic A/A+ setups and provides AI-assisted research and explanations. It is not an automated trading system.

## Goals
- Collect public NSE EOD reports and, after entitlement verification, FYERS and Shahi data.
- Preserve source provenance, timestamps, symbol identity and quality status.
- Build independent engines for Quarter Theory, Virgin Intelligence, MTF VWAP, volume, options/OI and market regime/news.
- Qualify setups using deterministic rules and versioned evidence.
- Use AI for bounded research, anomaly investigation, summaries and reporting.
- Provide a local browser dashboard, historical research and alerts.

## Non-goals
- No broker order placement or automated execution.
- No Order Flow, footprint or cumulative-delta engine.
- No modification of or runtime dependency on `ajithelectrical/NIFTY-OFA`.
- No AI-generated levels/signals that bypass deterministic engines.
- No unsupported claims of aggressor-side activity, passive absorption or institutional intent.
- No redistribution of exchange/broker data until usage rights are confirmed.

## Approaches considered
1. **GitHub-first, then local runtime — selected.** Auditable design, contracts and tests can be established now. Local execution will be added when an actual Windows/VS Code bridge is available.
2. **Local VS Code-first.** Better for live integration tests, but no local terminal bridge is currently connected.
3. **Cloud-first.** Always-on operation, but premature infrastructure, cost and secrets complexity before data contracts are validated.

## Architecture
1. Source adapters: NSE public EOD, FYERS, Shahi and approved news/event sources.
2. Raw capture: retain original artifacts, retrieval metadata, timestamps, checksums and schema versions.
3. Normalization/validation: canonical typed records, instrument mapping, calendar checks and quarantine of malformed/unknown data.
4. Deterministic engines: Quarter Theory; Virgin; MTF VWAP; Volume; Options/OI; Regime/News.
5. Decision/research: deterministic A/A+ engine; AI supervisor for evidence summaries, anomaly checks and research coordination.
6. Presentation: local browser dashboard, alerts and historical reports.

AI is an interpretation/orchestration layer, not a source of calculated values.

## Methodology gates
### Quarter Theory
Two historical variants need reconciliation against the approved methodology and Pine Script:
- Named blocks: Q1 09:15–10:45, Q2 10:45–12:15, Q3 12:15–13:45, Q4 13:45–15:15 plus settlement.
- Equal quarters: four 93.75-minute periods within the 375-minute session.

Verify TDO/TWO/TMO, holiday handling and expiry-calendar transitions before coding. Never mix variants in one backtest.

### Virgin Intelligence
Known Daily baseline: unresolved Daily Virgin 25% and 75% levels only; mitigated levels are permanently removed; eligibility begins the next trading day. Verify weekly/monthly definitions, level construction, touch tolerance and calendar exceptions before coding.

### MTF VWAP
Explicit session boundaries, aggregation and reset rules; provenance retained; incomplete inputs rejected where required.

### Volume
Candidate measures: relative volume, expansion/contraction, activity around quarter transitions/VWAP/Virgin levels, price-volume divergence and multi-timeframe participation. Volume profile only where source granularity supports it. Do not infer aggressor activity or absorption without evidence.

### Options/OI
Use verified contract masters and expiry calendars. Distinguish EOD OI from intraday snapshots and retain source/time.

### Regime/news
Store source, publication/retrieval times, relevance and usage restrictions. AI summaries link to evidence and separate facts from interpretation.

### A/A+ setup engine
Each setup records instrument/timeframe, ruleset version, source window, quality status, qualifying/failed conditions, timestamp, invalidation/expiry and reproducibility metadata. AI confidence alone cannot qualify a setup.

## Technology baseline
- Windows initially; Python 3.12.
- SQLite for operational records; CSV for research interchange.
- Parquet reconsidered only after at least three years of data and measured need.
- FastAPI only at a genuine service boundary; local browser dashboard.
- Independently testable adapters.
- Secrets kept outside Git.
- AI provider abstraction; collectors and deterministic engines operate without AI.

## Data provenance
Retain source, source symbol, canonical instrument, exchange/segment, exchange and retrieval timestamps with timezone, report/event type, schema version, raw artifact reference, checksum and validation status. Store only fields actually supplied. A quote snapshot is not an individual trade print; a depth snapshot is not a full order-event history.

## NSE data policy
Use the official NSE reports portal as the initial EOD discovery source: https://www.nseindia.com/all-reports . Recheck current report names, formats and circulars at implementation time. Format/version detection is mandatory; do not assume legacy report formats remain current. Public accessibility does not automatically grant redistribution or commercial-use rights.

FYERS and Shahi adapters must follow current documentation and actual account entitlements. Do not infer individual trade prints, aggressor flags, sequence numbers or guaranteed update cadence from quote/depth snapshots.

## Reliability and validation
- Measure collector health separately from AI availability.
- Track feed freshness, gaps, reconnects and source-specific quality.
- Preserve raw inputs for parser replay.
- Test missing/duplicate/out-of-order data, timezone boundaries, holidays, expiry and contract-master changes, malformed files.
- Track precision, false positives, missed setups and expectancy by regime/weekday/expiry.
- Freeze an engine only after methodology, tests, limitations and validation report are documented.

## Security and project boundaries
Repository remains Public by user decision. Never commit API keys, tokens, personal identifiers, broker account details or private exports. Keep local databases, raw data and `.env` outside tracked paths. NAIS must not modify or depend on NIFTY-OFA. Do not claim local execution or background agents unless connected and verified.

## Delivery policy
For each module: define requirements/source contract; write tests; implement deterministic behaviour; run tests and data-quality checks; review code and limitations; produce validation report; freeze interfaces; then start the next module.

## First implementation scope
Repository safety, Python package foundation and NSE EOD ingestion only. Do not implement analytical engines in the first increment.
