# FYERS Nifty Futures Historical Data Acquisition

**Status:** Research baseline; implementation pending authenticated local smoke test.
**Target:** One year of 5-minute Nifty Futures candles for Quarter Theory verification.
**Repository:** NAIS only. Do not modify or depend on NIFTY-OFA.

## Approved acquisition rules

- Underlying: Nifty 50 Futures.
- Resolution: `5` (five minutes).
- Window: rolling one-year Standard-plan active intraday window, with requested start/end dates recorded in the run manifest.
- Preserve the exact FYERS contract symbol and expiry for each individual contract.
- Preserve raw API responses and normalized CSV output separately.
- Request open interest where supported; absence of OI must be recorded, not fabricated.
- Do not silently replace individual contracts with `NSE:NIFTY1!` or another continuous/back-adjusted series.
- No order, trade, funds, or other transaction endpoints. This collector is read-only.

## FYERS API facts verified against current official documentation

1. Active historical candles use `GET /data/history`; `resolution="5"`, `date_format=1`, `range_from`, `range_to`, and `oi_flag=1` where available.
2. Minute-resolution history is limited to 100 calendar days per request.
3. FYERS Standard active-contract intraday history is documented as the last one year. The exact availability for each symbol must be confirmed from the returned data.
4. Expired F&O history requires the expired-contract workflow: expiry dates -> exact expired contract symbol -> expired contract candles.
5. Standard expired F&O intraday history is documented as last two years, with 10 expired intraday candle requests per day.
6. Candle timestamps mark the start of the interval. Core fields are timestamp, open, high, low, close, volume; optional OI is appended when requested.
7. Expired API can return `s="no_data"` with an empty candle list. This is a valid empty response, not a successful data capture.
8. Standard Data API rate limits are documented as 5 requests/second, 50/minute and 5,000/day; expired intraday's separate 10/day limit remains the binding constraint for that endpoint.

## Official references

- Historical Data API: https://fyers.in/api-docs/v3/api/market-data/historical-data
- Expired F&O overview: https://fyers.in/api-docs/v3/api/market-data/expired-fo-data/
- Get Expiry Dates: https://fyers.in/api-docs/v3/api/market-data/expired-fo-data/get-expiry-dates/
- Get Expired Contracts: https://fyers.in/api-docs/v3/api/market-data/expired-fo-data/get-expired-contracts/
- Get Expired F&O Data: https://fyers.in/api-docs/v3/api/market-data/expired-fo-data/get-expired-fo-data/
- Standard/Prime limits: https://support.fyers.in/portal/en/kb/articles/what-are-the-fyers-api-rate-limits-for-standard-and-prime-plans

## Implementation workstreams

### A. API contract and entitlement
- Verify authentication and Market Data permission without printing secrets.
- Confirm SDK method names and current endpoint response shapes from official docs.
- Confirm active versus expired contract coverage for the exact date window.

### B. Contract discovery
- Discover expiry dates for `NSE:NIFTY50-INDEX`.
- Resolve exact futures symbols for each expiry using FYERS response values.
- Include only contracts overlapping the target window.
- Preserve contract master/symbol response snapshots and retrieval timestamps.

### C. Candle collection
- Active contract: use the active history endpoint in <=100-calendar-day chunks.
- Expired contracts: use expired-history endpoint in <=100-calendar-day chunks; schedule no more than 10 expired intraday candle requests per Standard-plan day.
- Resume safely from a manifest; do not re-download completed identical chunks unnecessarily.
- Handle `ok`, `no_data`, API errors, HTTP errors, 429 and retry-after headers distinctly.
- Never retry a hard validation error as if it were a transient network failure.

### D. Data validation
- Validate required columns and numeric values.
- Convert epoch timestamps to Asia/Kolkata for analysis while retaining the original epoch.
- Validate OHLC relationships, non-negative volume, duplicate timestamps, ordering, session bounds and expected 5-minute intervals.
- Check each contract's valid trading window and expiry.
- Report missing candles separately from exchange holidays and known session breaks; do not fabricate candles.
- Preserve raw response, normalized CSV, checksums, request metadata and quality report.

### E. Security and runtime
- Credentials remain in a local ignored `.env` or supported secret store. Never commit tokens or app secrets.
- Do not expose token values in logs, exception text or diagnostic output.
- Do not add any order-placement capability.
- Provide a one-command Windows launcher that discovers its own project root; do not require the user to know the clone path.
- Local authenticated execution is required; GitHub Actions must not receive the user's broker token.

## Freeze gate

Do not declare the dataset complete until the local authenticated run records:
- actual start/end timestamps per contract,
- exact symbols and expiry dates,
- API request counts and plan-limit compliance,
- raw and normalized row counts,
- duplicate and invalid-row counts,
- missing-session/candle report,
- OI availability,
- reproducible checksums and a final coverage report.

The FYERS collector is a separate data-source module. It does not authorize implementation of Quarter Theory calculations until the approved QT methodology and Pine Script reference have been reconciled.
