"""Compute selection flags from CLI reach the launcher spec."""

import sys

from launcher import __main__ as cli


def test_cli_compute_filters(monkeypatch, capsys):
    captured = {}

    def run(spec):
        captured.update(spec)
        return {"run_id": "test", "cells": []}

    monkeypatch.setattr(cli, "run_campaign", run)
    monkeypatch.setattr(
        sys,
        "argv",
        ["launcher", "--config", "g0", "--compute", "--include-remote", "--include-probe"],
    )
    cli.main()
    assert captured["compute"] is True
    assert captured["include_remote"] is True
    assert captured["include_probe"] is True
    assert "test" in capsys.readouterr().out


def test_cli_full_grid_mode(monkeypatch, capsys):
    captured = {}

    def run(spec):
        captured.update(spec)
        return {"run_id": "test", "cells": []}

    monkeypatch.setattr(cli, "run_campaign", run)
    monkeypatch.setattr(
        sys,
        "argv",
        ["launcher", "--mode", "full_grid", "--config", "g0", "--legal-episodes", "10"],
    )
    cli.main()
    assert captured["mode"] == "full_grid"
    assert captured["legal_episodes"] == {"mode": "point", "point": 10}
    assert "test" in capsys.readouterr().out
