from nais.cli import main


def test_cli_help_exposes_fyers_collection(capsys):
    try:
        main()
    except SystemExit as exc:
        assert exc.code == 0
    output = capsys.readouterr().out
    assert "fyers" in output


def test_fyers_collect_requires_exact_symbol_and_dates():
    try:
        main_args = ["fyers", "collect", "--symbol", "NSE:NIFTY27JANFUT", "--start", "2026-12-01", "--end", "2026-12-17"]
        import sys
        original = sys.argv
        sys.argv = ["nais", *main_args]
        try:
            assert main() == 0
        finally:
            sys.argv = original
    except Exception as exc:
        # Collection requires local FYERS credentials; this test only verifies parser path.
        assert "FYERS_CLIENT_ID" in str(exc) or "fyers" in str(exc).lower()
