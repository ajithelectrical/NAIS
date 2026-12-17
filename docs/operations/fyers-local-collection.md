# FYERS local collection setup

## Security

The collector reads `FYERS_CLIENT_ID` and `FYERS_ACCESS_TOKEN` from the local process environment. Never paste credentials into chat, source files, issue comments, or GitHub Actions. Do not print token values.

## Windows setup

1. Clone or update the NAIS repository on the Windows machine.
2. Open PowerShell in any directory and invoke the script by its full path, or run it from the repository's `scripts` directory. The script derives the project root from its own location.
3. Configure the two environment variables in the local PowerShell session using the user's own secure process.
4. Run `scripts/run_fyers_collection.ps1`.

The current first implementation supplies a testable history adapter and CSV/manifest writer. It does not yet perform automatic contract discovery or claim a completed dataset. Authenticated smoke test and coverage report are required before data collection is considered active.

## Data output

Downloaded data belongs under the ignored local `data/` directory, never in Git. Each contract receives a normalized five-minute CSV and a JSON manifest with request count, row count, and SHA-256.
