"""Reach of the control failures: the committed summary must match the published totals."""

import importlib.util
import json
from pathlib import Path

import duckdb

_P = Path(__file__).resolve().parents[2] / "scripts" / "ele2026" / "alcance_falhas.py"
_spec = importlib.util.spec_from_file_location("alcance_falhas", _P)
A = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(A)

OUT = Path(__file__).resolve().parents[2] / "data/parquet/2026/t2/ac_urna_vencida/alcance.json"


def test_reach_sums_by_model():
    con = duckdb.connect()
    con.execute("""create table v as select * from (values
        ('UE2013', 10, 4, 5), ('UE2013', 20, 8, 9), ('UE2022', 7, 3, 3))
        t(modelo, comparecimento, v13, v22)""")
    models = A.reach(con, "v")
    assert models["UE2013"] == {"bus": 2, "comparecimento": 30, "v13": 12, "v22": 14}
    assert A.add(models, A.EXPIRED_CA)["bus"] == 2


def test_committed_summary_matches_official_totals():
    d = json.loads(OUT.read_text())
    assert d["1t"]["total"]["bus"] == d["2t"]["total"]["bus"] == 499207
    assert (d["2t"]["total"]["v13"], d["2t"]["total"]["v22"]) == (64256232, 59826041)
    assert d["1t"]["ac_vencida"]["bus"] + d["2t"]["ac_vencida"]["bus"] == 199942
