"""Tests for scripts/ele2026/ac_urna_vencida.py."""

import importlib.util
from pathlib import Path

import pandas as pd

_P = Path(__file__).resolve().parents[2] / "scripts" / "ele2026" / "ac_urna_vencida.py"
_spec = importlib.util.spec_from_file_location("ac_urna_vencida", _P)
mod = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(mod)


def test_serial_inversions_detects_a_backdated_certificate():
    dates = pd.to_datetime(["2026-07-01", "2026-07-10", "2026-08-01", "2026-08-02"])
    df = pd.DataFrame({"serial_num": [1, 2, 3, 4], "not_before": dates})
    assert mod.serial_inversions(df) == 0
    # Serial 4 issued last but dated before the expiry: must be caught.
    df.loc[3, "not_before"] = pd.Timestamp("2026-07-05")
    assert mod.serial_inversions(df) == 1


def test_within_place_ignores_place_level_and_finds_planted_effect():
    rows = []
    for p in range(40):
        base = 0.2 + 0.015 * p
        rows += [{"place": f"p{p}", "x": x, "y": base + 0.05 * x} for x in (0, 0, 1, 1)]
    # Places with a single group carry no information and must be dropped.
    rows += [{"place": "only", "x": 1, "y": 0.99}] * 5
    r = mod.within_place(pd.DataFrame(rows), "y", "x", reps=20)
    assert r["diferenca_pp"] == 5.0
    assert r["locais"] == 40
    assert r["secoes"] == 160
