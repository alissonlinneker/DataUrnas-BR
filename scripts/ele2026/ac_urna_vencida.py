#!/usr/bin/env python3
"""Expired AC URNA certificate and scrapped machines: what the data can tell.

Two questions, answered only with files already collected by this project:

1. AC URNA (issuer of the UE2013 and UE2015 machine certificates) expired on
   2026-07-18 and was still used. How many sections depend on it, were the
   certificates issued after that date backdated, and do those machines vote
   differently from the others in the same polling place?
2. Were the models sent to scrap (UE2010 and UE2011) used in 2026?

Backdating check: a CA numbers its certificates in sequence, so a certificate
with a forged issue date would break the order between serial and date.

Usage:
  uv run --no-project --with duckdb --with pandas --with numpy --with pytz \
    python scripts/ele2026/ac_urna_vencida.py
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
SCRAPPED = ("UE2010", "UE2011")


def serial_inversions(df: pd.DataFrame) -> int:
    """Count certificates dated before one that has a lower serial number."""
    d = df.sort_values("serial_num")
    return int((d["not_before"] < d["not_before"].cummax()).sum())


def within_place(df: pd.DataFrame, y: str, x: str, reps: int = 10000) -> dict:
    """Difference in y between x=1 and x=0 inside the same polling place.

    Only places that have both groups count. The 95% interval resamples places.
    """
    d = df[[y, x, "place"]].dropna()
    d = d[d.groupby("place")[x].transform("nunique") > 1]
    dy = d[y] - d.groupby("place")[y].transform("mean")
    dx = d[x] - d.groupby("place")[x].transform("mean")
    t = pd.DataFrame({"p": d["place"], "n": dx * dy, "d": dx * dx}).groupby("p").sum()
    n, q = t["n"].to_numpy(), t["d"].to_numpy()
    rng = np.random.default_rng(1)
    idx = [rng.integers(0, len(n), len(n)) for _ in range(reps)]
    boot = [n[i].sum() / q[i].sum() for i in idx]
    return {
        "diferenca_pp": round(100 * n.sum() / q.sum(), 3),
        "ic95_pp": [round(100 * float(v), 3) for v in np.percentile(boot, [2.5, 97.5])],
        "secoes": len(d),
        "locais": len(t),
    }


def main() -> None:
    import duckdb

    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--data", type=Path, default=ROOT / "data" / "parquet")
    ap.add_argument("--out", type=Path,
                    default=ROOT / "data/parquet/2026/t2/ac_urna_vencida/resumo.json")
    a = ap.parse_args()

    con = duckdb.connect()
    con.execute("set timezone='UTC'")
    cn = "upper(regexp_extract(cert_subject,'CN=([^,]+)',1))"
    t2 = a.data / "2026/t2/certificados/secoes.parquet"
    t1 = a.data / "2026/integridade/secoes.parquet"
    s22 = a.data / "2022/integridade/secoes.parquet"
    votes = a.data / "2026/t2/efeito_urna/secoes_2026.parquet"

    c2 = con.sql(f"""select uf, cd_mun, zona, secao, emissor, serial, cert_sha256,
        not_before::timestamp not_before, ac_not_after::timestamp ac_not_after
        from '{t2}'""").df()
    c2["serial_num"] = [int(v, 16) for v in c2["serial"]]
    ac = c2[c2["emissor"] == "AC URNA"]
    late = ac[ac["not_before"] > ac["ac_not_after"]]
    c1 = con.sql(f"""select cert_serial, cert_sha256 from '{t1}'
        where cert_issuer like '%CN=AC URNA'""").df()
    c1["serial_num"] = [int(v, 16) for v in c1["cert_serial"]]
    # Round 1 has no issue date for every section: the serial places it in time.
    late1 = c1[c1["serial_num"] >= late["serial_num"].min()]
    seen = set(late["serial_num"]) | set(late1["serial_num"])
    # Observed range only: serials before the first and after the last late
    # certificate seen cannot be dated, so this is not a count of issued ones.
    span = int(max(seen) - min(seen) + 1)
    last_valid = int(ac.loc[ac["not_before"] <= ac["ac_not_after"], "serial_num"].max())

    control = {}
    for issuer in ("AC UE2020", "AC UE2022"):
        w = c2[(c2["emissor"] == issuer) & (c2["not_before"] >= late["not_before"].min())]
        n = int(w["serial_num"].max() - w["serial_num"].min() + 1)
        control[issuer] = {"faixa_de_series": n, "vistos_2t": len(w)}

    v = con.sql(f"""select uf, cd_mun, zona, secao, uf||cd_mun||zona||local_fe_t2 place,
        v13_t2, v22_t2, f13_2p_t1 t1, f13_2p_t2 t2, f13_2p_22t2 t2_2022
        from '{votes}' where uf <> 'zz'""").df()
    key = ["uf", "cd_mun", "zona", "secao"]
    flag = c2[key].assign(expired=(c2["emissor"] == "AC URNA").astype(int),
                          late=c2.index.isin(late.index).astype(int))
    v = v.merge(flag, on=key)
    v["t1_para_t2"] = v["t2"] - v["t1"]
    v["2022_para_2026"] = v["t2"] - v["t2_2022"]
    # Same sections in every outcome, otherwise the rows are not comparable.
    paired = v.dropna(subset=["t1", "t2", "t2_2022"])
    outcomes = ["t1", "t2", "t1_para_t2", "t2_2022", "2022_para_2026"]
    ex, ok = v[v["expired"] == 1], v[v["expired"] == 0]
    margin = int(v["v13_t2"].sum() - v["v22_t2"].sum())

    con.execute(f"""create table m22 as select distinct modelo_urna m, {cn} cn
        from '{s22}' where cert_subject is not null""")
    con.execute(f"""create table m26 as select upper(cn) cn, modelo m from '{t2}'
        union select {cn}, modelo_urna from '{t1}' where cert_subject is not null""")
    reuse = con.sql("""select m, count(distinct cn), count(distinct cn)
        filter (cn in (select cn from m26)) from m22 group by 1 order by 1""").fetchall()
    models26 = [r[0] for r in con.sql("select distinct m from m26 order by 1").fetchall()]
    sections22 = con.sql(f"""select turno, count(*), sum(assinatura_valida::int)
        from '{s22}' where modelo_urna in {SCRAPPED} group by 1 order by 1""").fetchall()

    # Machine numbers seen in 2022 and absent in 2026, to match against an
    # official list of destroyed machines if one is ever published.
    a.out.parent.mkdir(parents=True, exist_ok=True)
    con.sql(f"""select substr({cn}, 5) numero_urna, modelo_urna modelo, upper(uf) uf,
        string_agg(distinct turno::varchar, '+' order by turno::varchar) turnos_2022
        from '{s22}' where cert_subject is not null and {cn} not in (select cn from m26)
        group by all order by 1, 3""").write_csv(
            str(a.out.parent / "urnas_2022_ausentes_2026.csv.gz"), compression="gzip")

    out = {
        "ac_urna": {
            "secoes_1t": len(c1), "secoes_2t": len(ac),
            "secoes_2_turnos": len(c1) + len(ac),
            "certificados_distintos": len(set(c1["cert_sha256"]) | set(ac["cert_sha256"])),
            "inversoes_serie_x_data": serial_inversions(ac),
        },
        "emitidos_apos_vencimento": {
            "certificados_distintos": len(seen), "ocorrencias": len(late) + len(late1),
            "primeiro": str(late["not_before"].min()), "ultimo": str(late["not_before"].max()),
            "faixa_de_series": span, "series_nao_vistas": span - len(seen),
            "ultima_serie_antes_do_vencimento": last_valid,
            "series_sem_data_antes_da_faixa": int(min(seen)) - last_valid - 1,
            "votos_13_2t": int(v.loc[v["late"] == 1, "v13_t2"].sum()),
            "votos_22_2t": int(v.loc[v["late"] == 1, "v22_t2"].sum()),
            "controle_acs_validas": control,
        },
        "voto_ac_vencida_x_valida_mesmo_local": {y: within_place(paired, y, "expired") for y in outcomes},
        "votos_2t_sem_exterior": {
            "ac_vencida": [int(ex["v13_t2"].sum()), int(ex["v22_t2"].sum())],
            "ac_valida": [int(ok["v13_t2"].sum()), int(ok["v22_t2"].sum())],
            "desvio_necessario_pp": round(
                100 * margin / 2 / float(ex["v13_t2"].sum() + ex["v22_t2"].sum()), 2),
        },
        "modelos": {
            "usados_em_2026": models26,
            "urnas_2022_vistas_em_2026": {m: {"em_2022": n, "em_2026": k} for m, n, k in reuse},
            "secoes_2022_ue2010_ue2011": {
                f"{t}T": {"secoes": n, "assinatura_valida": int(k)} for t, n, k in sections22},
        },
    }
    a.out.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
