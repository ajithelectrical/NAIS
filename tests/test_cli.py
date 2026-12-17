import sys

import nais.cli as cli


def test_cli_help_exposes_fyers_collection(capsys, monkeypatch):
    monkeypatch.setattr(sys, "argv", ["nais"])
    assert cli.main() == 0
    assert "fyers" in capsys.readouterr().out


def test_fyers_collect_dispatches_without_network(monkeypatch):
    called = []
    monkeypatch.setattr(cli, "_fyers_collect", lambda args: called.append(args) or 0)
    monkeypatch.setattr(sys, "argv", [
        "nais", "fyers", "collect", "--symbol", "NSE:NIFTY27JANFUT",
        "--start", "2026-12-01", "--end", "2026-12-17",
    ])
    assert cli.main() == 0
    assert len(called) == 1
    assert called[0].symbol == "NSE:NIFTY27JANFUT"
    assert called[0].expired is False


def test_fyers_discover_dispatches_without_network(monkeypatch):
    called = []
    monkeypatch.setattr(cli, "_fyers_discover", lambda args: called.append(args) or 0)
    monkeypatch.setattr(sys, "argv", [
        "nais", "fyers", "discover", "--start", "2025-12-17", "--end", "2026-12-17",
    ])
    assert cli.main() == 0
    assert len(called) == 1
    assert called[0].underlying == "NSE:NIFTY50-INDEX"
