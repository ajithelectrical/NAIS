"""NAIS command-line entry point."""
from __future__ import annotations

import argparse
import json
from datetime import date
from pathlib import Path


def _fyers_collect(args: argparse.Namespace) -> int:
    from nais.sources.fyers.history import build_sdk_client, collect_contract

    client = build_sdk_client()
    result = collect_contract(
        client,
        symbol=args.symbol,
        start=date.fromisoformat(args.start),
        end=date.fromisoformat(args.end),
        output_dir=Path(args.output_dir),
        expired=args.expired,
        include_oi=not args.no_oi,
        budget_ledger_path=Path(args.budget_ledger) if args.budget_ledger else None,
    )
    print(f"Collected {result['row_count']} candles for {result['symbol']}")
    print(f"CSV: {result['csv_path']}")
    print(f"Manifest SHA-256: {result['sha256']}")
    print(f"Requests: {result['request_count']}")
    return 0



def _fyers_discover(args: argparse.Namespace) -> int:
    from nais.sources.fyers.discovery import discover_active_futures, discover_expired_futures
    from nais.sources.fyers.history import build_sdk_client

    client = build_sdk_client()
    start = date.fromisoformat(args.start)
    end = date.fromisoformat(args.end)
    active = discover_active_futures(client, underlying=args.underlying, start=start, end=end)
    expired = discover_expired_futures(client, underlying=args.underlying, start=start, end=end)
    unique = {(row["symbol"], row["expiry"]): row for row in [*expired, *active]}
    contracts = sorted(unique.values(), key=lambda row: (row["expiry"], row["symbol"]))
    payload = {
        "provider": "fyers", "underlying": args.underlying,
        "requested_start": args.start, "requested_end": args.end,
        "contracts": contracts,
        "note": "Exact contract list only; candle availability and first-trading dates must be verified by collection.",
    }
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"Discovered {len(contracts)} exact futures contracts")
    print(f"Discovery file: {output}")
    return 0

def main() -> int:
    parser = argparse.ArgumentParser(prog="nais", description="NAIS market intelligence")
    parser.add_argument("--version", action="store_true", help="show package version")
    commands = parser.add_subparsers(dest="command")
    fyers = commands.add_parser("fyers", help="FYERS market-data operations")
    fyers_commands = fyers.add_subparsers(dest="fyers_command", required=True)
    collect = fyers_commands.add_parser("collect", help="collect one exact futures contract's 5-minute candles")
    collect.add_argument("--symbol", required=True, help="exact FYERS contract symbol, e.g. NSE:NIFTY...FUT")
    collect.add_argument("--start", required=True, help="inclusive start date YYYY-MM-DD")
    collect.add_argument("--end", required=True, help="inclusive end date YYYY-MM-DD")
    collect.add_argument("--output-dir", default="data/fyers", help="local output directory (default: data/fyers)")
    collect.add_argument("--expired", action="store_true", help="use expired F&O endpoint and its daily request budget")
    collect.add_argument("--no-oi", action="store_true", help="do not request Open Interest")
    collect.add_argument("--budget-ledger", help="optional persistent expired-request budget JSON path")
    discover = fyers_commands.add_parser("discover", help="discover exact active and expired futures contracts")
    discover.add_argument("--underlying", default="NSE:NIFTY50-INDEX")
    discover.add_argument("--start", required=True, help="inclusive start date YYYY-MM-DD")
    discover.add_argument("--end", required=True, help="inclusive end date YYYY-MM-DD")
    discover.add_argument("--output", default="data/fyers/contracts.json")
    args = parser.parse_args()
    if args.version:
        from nais import __version__
        print(__version__)
        return 0
    if args.command == "fyers" and args.fyers_command in {"collect", "discover"}:
        if date.fromisoformat(args.end) < date.fromisoformat(args.start):
            parser.error("--end must not precede --start")
        if args.fyers_command == "collect":
            return _fyers_collect(args)
        return _fyers_discover(args)
    parser.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
