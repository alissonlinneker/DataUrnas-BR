"""Reach of the control failures: ballot reports and votes per urn model and certificate authority.

Counts, for both rounds of 2026, how many BUs (and how many votes) came from each urn model,
so that each failure in docs/falhas-de-controle-2026.md can state its own reach.
Reach means "depends on a control that failed or cannot be checked", not "was changed".

Usage:
    uv run --no-project --with duckdb python scripts/ele2026/alcance_falhas.py
"""

import argparse
import json
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[2]
# Models listed as test objects in the public security test notices.
TESTED = {2023: ("UE2020", "UE2022"), 2025: ("UE2022",)}
EXPIRED_CA = ("UE2013", "UE2015")


def reach(con, table: str) -> dict:
    """BUs, turnout and votes per model of one table with model, comparecimento, v13 and v22."""
    rows = con.execute(f"""select modelo, count(*), sum(coalesce(comparecimento, 0)), sum(v13), sum(v22)
        from {table} group by 1 order by 1""").fetchall()
    return {m: {"bus": n, "comparecimento": int(c), "v13": int(a), "v22": int(b)}
            for m, n, c, a, b in rows}


def add(models: dict, names) -> dict:
    """Sum of the given models."""
    return {k: sum(models[m][k] for m in names if m in models)
            for k in ("bus", "comparecimento", "v13", "v22")}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--data", type=Path, default=ROOT / "data" / "parquet")
    ap.add_argument("--out", type=Path,
                    default=ROOT / "data/parquet/2026/t2/ac_urna_vencida/alcance.json")
    a = ap.parse_args()
    con = duckdb.connect()
    base = a.data / "2026/t2/dados_abertos/normalizados"
    out = {}
    for t in (1, 2):
        con.execute(f"""create or replace view v as select 'UE20' || modelo modelo,
            comparecimento, coalesce(v13, 0) v13, coalesce(v22, 0) v22
            from '{base}/bu_t{t}.parquet' where modelo is not null""")
        models = reach(con, "v")
        out[f"{t}t"] = {
            "modelos": models,
            "total": add(models, models),
            "ac_vencida": add(models, EXPIRED_CA),
            "fora_do_teste_2025": add(models, [m for m in models if m not in TESTED[2025]]),
        }
    a.out.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n")
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
