# FYERS local collection setup

## Security

The collector reads `FYERS_CLIENT_ID` and `FYERS_ACCESS_TOKEN` from the local process environment. Never paste credentials into chat, source files, issue comments, or GitHub Actions. Do not print token values. The collector is read-only and does not contain broker order-placement calls.

## Windows setup

1. Clone or update the NAIS repository on the Windows machine.
2. Configure `FYERS_CLIENT_ID` and `FYERS_ACCESS_TOKEN` in the local PowerShell session using your secure process.
3. Run the script from any directory, supplying an exact contract symbol and inclusive dates:

   ```powershell
   .\scripts\run_fyers_collection.ps1 -Symbol "NSE:NIFTY27JANFUT" -StartDate "2026-12-01" -EndDate "2026-12-17"
   ```

4. For a contract that has expired, add `-Expired`. The expired endpoint's Standard-plan daily request allowance is reserved in a persistent local ledger under the output directory before each API call. Failed and `no_data` calls are conservatively counted because they still consume provider requests.
5. Add `-NoOI` only when Open Interest is not required.

The equivalent CLI is:

```powershell
.\.venv\Scripts\python.exe -m nais.cli fyers collect --symbol "NSE:NIFTY27JANFUT" --start 2026-12-01 --end 2026-12-17 [--expired] [--no-oi]
```

The FYERS Futures Chain API lists currently available contracts; the expired workflow is expiry dates -> exact expired contract symbols -> expired candles. Discovery is available as a tested library layer. The current CLI intentionally collects one exact symbol per invocation rather than silently selecting or substituting a continuous futures symbol. Confirm each exact symbol from FYERS discovery/Symbol Master before collection.

## Contract discovery

Before collecting a date range, discover the exact active and expired contract symbols:

```powershell
.\.venv\Scripts\python.exe -m nais.cli fyers discover --start 2025-12-17 --end 2026-12-17 --output data/fyers/contracts.json
```

The command uses FYERS Futures Chain for currently listed contracts and the expiry-date/underlying-symbol APIs for expired contracts. It records the exact returned symbols; it does not invent a continuous symbol or infer a contract's first trading date. Review the generated JSON and collect each applicable contract with `fyers collect`. The expired daily request ledger may require collection to be spread across multiple days.

## Data output

Data is written under the ignored local `data/fyers/` directory by default. Each exact contract receives a normalized five-minute CSV and a JSON manifest with request count, row count, and SHA-256. The expired-request budget ledger is also local. Do not commit credentials, tokens, CSV market data, manifests, or budget ledgers.

## Validation boundary

Automated tests validate parsing, chunk planning, contract discovery, budget enforcement, and local persistence. They do not authenticate to FYERS or prove that a requested symbol/date range has candles. An authenticated local run and subsequent coverage/quality report are still required before this collection module can be frozen.
