# NAIS — Nifty AI Intelligence System

NAIS is an analytical-only market intelligence platform for Nifty Spot, Nifty Futures and Nifty Options. It is designed around deterministic research engines, auditable data provenance and a browser-based dashboard.

## Scope

- Quarter Theory research and deterministic session structure
- Daily, weekly and monthly Virgin-level intelligence
- Multi-timeframe VWAP
- Volume intelligence
- Options and open-interest intelligence
- Market regime and news intelligence
- Deterministic A/A+ setup qualification
- AI research supervision (AI does not alter raw data or deterministic calculations)

## Non-goals and safety boundaries

- No broker order placement or automated execution
- No dependency on the separate NIFTY-OFA project
- No credentials, tokens or private market data in this public repository
- Each module is implemented, tested, documented and frozen before the next module begins

## Initial technical baseline

- Python 3.12 target
- SQLite for operational storage
- CSV-first research interchange; consider Parquet only after three years of data
- Independent adapters for official public exchange reports and broker data feeds

See `docs/superpowers/specs/2026-12-16-nais-system-design.md` and `docs/superpowers/plans/2026-12-16-nais-foundation-and-eod-ingestion.md` for the approved design and implementation plan.
