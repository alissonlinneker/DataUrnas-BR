"""Which shapes of alteration would the statistical tests on section data notice?

Two questions, one engine:

1. Runoff of 2022 against runoff of 2026, same section. It does not use the 1st round
   of 2026, so it covers an alteration made in both rounds of 2026, which cancels out
   in the change between rounds. The reference is how much sections moved between
   earlier runoffs (2014 to 2018 and 2018 to 2022).
2. For every test and every shape of alteration (drawn sections, whole municipalities,
   one state or region, every section, one or both rounds), how many votes the test
   needs before it reacts.

Dispersion test. The change of a section is split in three levels: section inside its
municipality, municipality inside its state, and state. An alteration adds dispersion
at the level where it is uneven. If it is independent of the real change of the vote,
variances add up: observed^2 = real^2 + alteration^2. The real part is unknown, so the
script assumes it was at least as dispersed as in the calmest change between two rounds
of the three previous elections (the "floor"). What is left is the room for an
alteration. An alteration that needs more than that room is noticed. The room without
any floor is also reported: it assumes that the vote itself did not move at all.

Nothing here measures the chance that an alteration happened. The limits are the same
for an alteration in favour of either candidate only in order of magnitude; the script
computes the direction that would have produced the published winner (22 to 13).

Usage (section data of 2022 and 2026 are in the repository; the older files are
votacao_secao_2014_BR.zip and votacao_secao_2018_BR.zip from the TSE open data CDN):
    uv run --no-project --with duckdb --with pandas --with numpy --with pyarrow \
        python scripts/ele2026/poder_deteccao.py --antigos <folder with the two zips>
"""

import argparse
import hashlib
import json
import sys
import tempfile
import zipfile
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cenarios_inversao import GHOSTS, SWAP, slopes  # noqa: E402
from sem_biometria_probabilidade import non_digital_2022, vote_split  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
KEY = ["uf", "cd_mun", "zona", "secao"]
SEED = 20261221
MIN_VOTES = 50  # smaller sections move by tens of points with a few voters
LEVELS = ("secao_no_municipio", "municipio_na_uf", "uf")
RUNNER_UP = {2014: 45, 2018: 17}  # opponent of 13 in the runoff
SOUTHEAST, NORTHEAST = ("es", "mg", "rj", "sp"), ("al", "ba", "ce", "ma", "pb", "pe", "pi", "rn", "se")


# --- data -----------------------------------------------------------------
def load_2022(con, d: Path) -> pd.DataFrame:
    """Both rounds of 2022 in one row per section."""
    return con.execute(f"""
        with v as (
          select secao_id, coalesce(sum(quantidade) filter (codigo_candidato = 13), 0) v13,
                 coalesce(sum(quantidade) filter (codigo_candidato = 22), 0) v22
          from read_parquet(['{d}/votos_t1_a.parquet', '{d}/votos_t1_b.parquet', '{d}/votos_t2.parquet'])
          where codigo_cargo = 1 and eleicao_id in (544, 545) and tipo_voto = 'nominal' group by 1),
        s as (select turno, uf, municipio cd_mun, zona, secao, eleitores_aptos aptos,
                     comparecimento comp, comp_biometrico bio, lib_codigo lib, v13, v22
              from '{d}/secoes.parquet' s join v on v.secao_id = s.id where uf <> 'zz')
        select a.uf, a.cd_mun, a.zona, a.secao, a.aptos aptos_1, a.comp comp_1, a.v13 v13_1, a.v22 v22_1,
               a.bio bio_1, a.lib lib_1, b.bio bio_2, b.lib lib_2,
               b.aptos aptos_2, b.comp comp_2, b.v13 v13_2, b.v22 v22_2
        from (from s where turno = 1) a join (from s where turno = 2) b using (uf, cd_mun, zona, secao)
        order by all""").df()


def load_2026(con, d: Path) -> pd.DataFrame:
    """Both rounds of 2026, with the three ways of releasing a voter and the polling place."""
    return con.execute(f"""
        with v as (select uf, cd_mun, zona, secao,
                     coalesce(sum(votos) filter (numero = 13), 0) v13,
                     coalesce(sum(votos) filter (numero = 22), 0) v22
                   from '{d}/2026/votos_presidente_2026.parquet' where tipo_voto = 'nominal' group by all)
        select a.uf, a.cd_mun, a.zona, a.secao, a.local_votacao, a.aptos aptos_1, a.comparecimento_bu comp_1,
               v.v13 v13_1, v.v22 v22_1, b.aptos aptos_2, b.comparecimento comp_2, b.v13 v13_2, b.v22 v22_2,
               a.comp_sem_biometria sem_bio_1, a.habilitados_biometria hab_bio_1,
               a.habilitados_biografia hab_biog_1, b.comp_sem_biometria sem_bio_2,
               b.habilitados_biometria hab_bio_2, b.habilitados_biografia hab_biog_2
        from '{d}/2026/secoes_2026.parquet' a join v using (uf, cd_mun, zona, secao)
        join '{d}/2026/t2/secoes_t2.parquet' b using (uf, cd_mun, zona, secao)
        where a.status = 'ok' and a.uf <> 'zz' order by a.uf, a.cd_mun, a.zona, a.secao""").df()


def load_old(con, folder: Path, year: int) -> tuple[pd.DataFrame, str]:
    """Both rounds of 2014 or 2018 from the TSE file (13 against the other finalist)."""
    zip_path = folder / f"votacao_secao_{year}_BR.zip"
    with tempfile.TemporaryDirectory() as tmp, zipfile.ZipFile(zip_path) as z:
        name = next(n for n in z.namelist() if n.endswith(".csv"))
        df = con.execute(f"""
            with v as (select lower(SG_UF) uf, lpad(CD_MUNICIPIO, 5, '0') cd_mun, lpad(NR_ZONA, 4, '0') zona,
                         lpad(NR_SECAO, 4, '0') secao, NR_TURNO t,
                         coalesce(sum(QT_VOTOS::int) filter (NR_VOTAVEL = '13'), 0) v13,
                         coalesce(sum(QT_VOTOS::int) filter (NR_VOTAVEL = '{RUNNER_UP[year]}'), 0) v22
                       from read_csv('{z.extract(name, tmp)}', delim = ';', quote = '"', header = true,
                                     all_varchar = true, encoding = 'latin-1')
                       where CD_CARGO = '1' and SG_UF <> 'ZZ' group by all)
            select a.uf, a.cd_mun, a.zona, a.secao, a.v13 v13_1, a.v22 v22_1, b.v13 v13_2, b.v22 v22_2
            from (from v where t = '1') a join (from v where t = '2') b using (uf, cd_mun, zona, secao)
            order by all""").df()
    return df, hashlib.sha256(zip_path.read_bytes()).hexdigest()


# --- dispersion by level --------------------------------------------------
def levels(change: np.ndarray, df: pd.DataFrame) -> dict[str, pd.Series]:
    """Deviations at each level, indexed by the unit used in the bootstrap."""
    s = pd.Series(np.asarray(change, float), index=pd.MultiIndex.from_frame(df[["uf", "cd_mun"]]))
    mun = s.groupby(level=[0, 1]).mean()
    uf = mun.groupby(level=0).mean()
    return {"secao_no_municipio": s - s.groupby(level=[0, 1]).transform("mean"),
            "municipio_na_uf": mun - mun.groupby(level=0).transform("mean"),
            "uf": uf - uf.mean()}


def spread(change: np.ndarray, df: pd.DataFrame, reps: int = 0, seed: int = SEED) -> dict:
    """Standard deviation at each level; with `reps`, also its bootstrap standard error."""
    rng = np.random.default_rng(seed)
    out = {}
    for name, dev in levels(change, df).items():
        g = dev.pow(2).groupby(level=list(range(dev.index.nlevels))).agg(["sum", "size"]).to_numpy(float)
        out[name] = float(np.sqrt(g[:, 0].sum() / g[:, 1].sum()))
        if reps:
            pick = rng.integers(0, len(g), (reps, len(g)))
            boot = np.sqrt(g[pick, 0].sum(1) / g[pick, 1].sum(1))
            out[f"ep_{name}"] = float(boot.std())
    return out


def room(observed: float, error: float, floor: float) -> float:
    """Dispersion left for an alteration, with the observed value taken 2 errors higher."""
    return float(np.sqrt(max((observed + 2 * error) ** 2 - floor**2, 0.0)))


def share(df: pd.DataFrame, t: str, d13=0.0, d22=0.0) -> np.ndarray:
    a, b = df[f"v13_{t}"].to_numpy(float) + d13, df[f"v22_{t}"].to_numpy(float) + d22
    return 100 * a / np.maximum(a + b, 1)


def enough(df: pd.DataFrame, rounds=("1", "2")) -> np.ndarray:
    return np.logical_and.reduce([(df[f"v13_{t}"] + df[f"v22_{t}"] >= MIN_VOTES).to_numpy() for t in rounds])


# --- shapes of alteration -------------------------------------------------
def shapes(df: pd.DataFrame, seed: int = SEED) -> list[tuple[str, np.ndarray]]:
    """Weight of each section: votes are spread in proportion to the weight."""
    rng = np.random.default_rng(seed)
    n = len(df)
    out = [(f"{f:.0%} das seções, sorteadas", (rng.random(n) < f).astype(float)) for f in (0.5, 0.25, 0.1, 0.05)]
    muns = df["cd_mun"].unique()
    for f in (0.5, 0.25, 0.1):
        out.append((f"{f:.0%} dos municípios, inteiros",
                    df["cd_mun"].isin(rng.choice(muns, int(len(muns) * f), replace=False)).to_numpy(float)))
    for name, ufs in (("um estado inteiro (SP)", ("sp",)), ("só o Nordeste", NORTHEAST),
                      ("só o Sudeste", SOUTHEAST)):
        out.append((name, df["uf"].isin(ufs).to_numpy(float)))
    out.append(("todas as seções", np.ones(n)))
    return out


def swap_effect(df: pd.DataFrame, weight: np.ndarray, both: bool) -> dict[str, np.ndarray] | None:
    """Points added to the share of 13 by a swap of SWAP votes, found by undoing it.

    The swap takes the same rate of the votes of 13 in every chosen section (and in the
    1st round too, if `both`). The effect is proportional to the number of votes."""
    held = float((df["v13_2"].to_numpy(float) * weight).sum())
    rate = SWAP / held
    if rate > 1:
        return None
    e2 = rate * weight * share(df, "2")
    return {"entre_turnos": e2 - (rate * weight * share(df, "1") if both else 0), "entre_eleicoes": e2}


def ghosts(df: pd.DataFrame, weight: np.ndarray, total: int, rng) -> np.ndarray:
    """Created votes per section: the same average in every chosen one, never above absences.

    Whole votes: the fraction is drawn, so a total below one vote per section is possible."""
    absent = (df["aptos_2"] - df["comp_2"]).clip(lower=0).to_numpy() * (weight > 0)
    lo, hi = 0.0, float(absent.max())
    for _ in range(40):  # average per section that reaches the total under the cap
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if np.minimum(absent, mid).sum() < total else (lo, mid)
    return np.minimum(absent, np.floor(hi) + (rng.random(len(df)) < hi % 1)).astype(int)


def first_noticed(totals: list[int], hits: list[bool]) -> int | None:
    """Smallest simulated total from which every larger one is noticed too."""
    out = None
    for total, hit in zip(reversed(totals), reversed(hits), strict=True):
        if not hit:
            break
        out = total
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--data", type=Path, default=ROOT / "data" / "parquet")
    ap.add_argument("--antigos", type=Path, required=True)
    ap.add_argument("--out", type=Path, default=ROOT / "data/parquet/2026/t2/poder_deteccao.json")
    ap.add_argument("--bootstrap", type=int, default=200)
    a = ap.parse_args()
    con = duckdb.connect()
    e22, e26 = load_2022(con, a.data), load_2026(con, a.data)
    old, sha = {}, {}
    for y in RUNNER_UP:
        old[y], sha[y] = load_old(con, a.antigos, y)
    elections = {**old, 2022: e22, 2026: e26}
    out = {"fontes_antigas_sha256": {f"votacao_secao_{y}_BR.zip": h for y, h in sha.items()},
           "minimo_de_votos_por_secao": MIN_VOTES}

    # 1. how much sections moved, in every pair available
    out["entre_turnos"] = {}
    for y, e in elections.items():
        e = e[enough(e)]
        c = share(e, "2") - share(e, "1")
        out["entre_turnos"][str(y)] = {"secoes": len(e), "media": float(c.mean()), **spread(c, e, a.bootstrap)}
    out["entre_segundos_turnos"] = {}
    for y0, y1 in ((2014, 2018), (2018, 2022), (2022, 2026)):
        m = elections[y0].merge(elections[y1], on=KEY, suffixes=("_a", "_b"))
        p = m.rename(columns={"v13_2_a": "v13_1", "v22_2_a": "v22_1", "v13_2_b": "v13_2", "v22_2_b": "v22_2"})
        p = p[enough(p)]
        c = share(p, "2") - share(p, "1")
        out["entre_segundos_turnos"][f"{y0}_{y1}"] = {
            "secoes": len(p), "media": float(c.mean()), **spread(c, p, a.bootstrap)}
    turnout = {}
    for y, e in ((2022, e22), (2026, e26)):
        # 644 sections of 2022 had more voters than electorate in the 1st round (a defect
        # of that base, fixed since: none today); sections whose electorate changed by over 10% are left out too
        e = e[enough(e) & (e["comp_1"] <= e["aptos_1"]) & (e["comp_2"] <= e["aptos_2"])
              & ((e["aptos_2"] / e["aptos_1"].clip(lower=1) - 1).abs() <= 0.1)]
        c = 100 * (e["comp_2"] / e["aptos_2"] - e["comp_1"] / e["aptos_1"]).to_numpy(float)
        turnout[str(y)] = {"media": float(c.mean()), **spread(c, e, a.bootstrap)}
    out["comparecimento_entre_turnos"] = turnout

    # 2. room for an alteration: floor = calmest change between rounds in 2014, 2018 and 2022
    floor = {k: min(out["entre_turnos"][str(y)][k] for y in (2014, 2018, 2022)) for k in LEVELS}
    seen = {"entre_turnos": out["entre_turnos"]["2026"],
            "entre_eleicoes": out["entre_segundos_turnos"]["2022_2026"]}
    rooms = {t: {k: room(o[k], o[f"ep_{k}"], floor[k]) for k in LEVELS} for t, o in seen.items()}
    caps = {t: {k: room(o[k], o[f"ep_{k}"], 0.0) for k in LEVELS} for t, o in seen.items()}
    turnout_room = {k: room(turnout["2026"][k], turnout["2026"][f"ep_{k}"], turnout["2022"][k]) for k in LEVELS}
    out["piso_da_dispersao_real"] = floor
    out["folga"] = {**rooms, "comparecimento_entre_turnos": turnout_room}

    # 3. swap: fewest votes that each comparison notices
    base = e26.merge(e22[KEY + ["v13_2", "v22_2"]], on=KEY, how="left", suffixes=("", "_22"))
    ok = enough(base)
    linked = ok & (base["v13_2_22"] + base["v22_2_22"] >= MIN_VOTES).to_numpy()
    use = {"entre_turnos": ok, "entre_eleicoes": linked}
    out["troca"] = []
    for name, w in shapes(e26):
        for both in (False, True):
            effect = swap_effect(e26, w, both)
            row = {"formato": name, "nos_dois_turnos": both,
                   "maximo_que_cabe_no_formato": int((e26["v13_2"].to_numpy() * w).sum())}
            for test in ("entre_turnos", "entre_eleicoes"):
                row[test] = None
                if effect is None:
                    continue
                sd = spread(effect[test][use[test]], e26[use[test]])
                limits = {k: SWAP * rooms[test][k] / sd[k] for k in LEVELS if sd[k] > 1e-9}
                level = min(limits, key=limits.get)
                needed = round(limits[level])
                fits = needed <= row["maximo_que_cabe_no_formato"]
                # None: not noticed even if every vote of 13 in the chosen sections were swapped
                row[test] = {"votos_para_ser_notada": needed if fits else None, "nivel": level,
                             "sem_piso": round(min(SWAP * caps[test][k] / sd[k] for k in limits)),
                             "ve_a_inversao": bool(limits[level] <= SWAP),
                             "dp_da_troca_que_inverte": {k: round(v, 3) for k, v in sd.items()}}
            out["troca"].append(row)
            print(json.dumps(row, ensure_ascii=False), flush=True)

    # 4. created votes, without fingerprint, 2nd round only. The comparison with the 2022
    # runoff would give the same answer if they had been created in both rounds.
    b = e26.dropna(subset=["sem_bio_1", "sem_bio_2"]).reset_index(drop=True)
    num = [c for c in b.columns if c not in KEY]
    b[num] = b[num].astype("int64")
    b = b[enough(b)].reset_index(drop=True)
    b["dd"] = b["hab_bio_2"] - b["hab_bio_1"]
    # slope test: same sections in both years, electorate stable between rounds
    both_years = b.merge(e22[enough(e22)], on=KEY, how="left", suffixes=("", "_22"))
    stable = ((both_years["aptos_2"] - both_years["aptos_1"]).abs() <= 5) & (
        (both_years["aptos_2_22"] - both_years["aptos_1_22"]).abs() <= 5)
    keep = stable.to_numpy()
    paired = both_years[stable]
    place = paired.groupby(["cd_mun", "zona", "local_votacao"]).ngroup().to_numpy()

    def slope(suffix: str, created=0) -> dict:
        d = {c: (paired[f"{c}_2{suffix}"] - paired[f"{c}_1{suffix}"]).to_numpy(float)
             for c in ("comp", "v13", "v22")}
        return slopes(d["comp"] + created, d["v13"] + created, d["v22"], place)

    control, seen_slope = slope("_22"), slope("")
    pair = [seen_slope["diferenca_13_menos_22"], control["diferenca_13_menos_22"]]
    # the test reacts when the advantage of 13 passes the higher of the two years by more
    # than they already differ; the standard error alone (0.002) would be too narrow a margin
    slope_limit = max(pair) + abs(pair[0] - pair[1])
    out["inclinacao_no_local"] = {"secoes": len(paired), "2022": control, "2026": seen_slope,
                                  "limite": slope_limit}
    # split test: the interval has to leave the range that the 2022 control already shows
    c22 = e22[enough(e22) & np.logical_and.reduce([
        (e22[f"lib_{t}"] <= e22[f"bio_{t}"]) & (e22[f"bio_{t}"] <= e22[f"comp_{t}"])
        for t in ("1", "2")])]
    nd1, nd2 = non_digital_2022(c22, "1"), non_digital_2022(c22, "2")
    control_split = vote_split(
        c22.assign(dnd=nd2 - nd1, dd=c22["comp_2"] - nd2 - c22["comp_1"] + nd1),
        "dnd", "dd", a.bootstrap, np.random.default_rng(SEED))
    split_limit = max(0, control_split["ic95_diferenca"][1])
    out["divisao_do_voto_2022"] = control_split
    out["votos_criados"] = []
    for name, w in shapes(b):
        rng = np.random.default_rng(SEED)
        totals, hits = [], {}
        for total in (100_000, 200_000, 500_000, 1_000_000, 2_000_000, GHOSTS):
            k = ghosts(b, w, total, rng)
            totals.append(int(k.sum()))
            sim = b.assign(v13_2=b["v13_2"] + k, dnd=b["sem_bio_2"] + b["hab_biog_2"] + k
                           - b["sem_bio_1"] - b["hab_biog_1"])
            turnout_effect = spread(100 * k / b["aptos_2"].to_numpy(float), b)
            share_effect = spread(share(sim, "2") - share(b, "2"), b)

            def passes(effect, limit):
                return any(effect[v] > limit[v] for v in LEVELS)

            for test, hit in (
                    ("divisao_do_voto_sem_digital",
                     vote_split(sim, "dnd", "dd", 50, rng)["ic95_diferenca"][0] > split_limit),
                    ("inclinacao_no_local",
                     slope("", k[keep])["diferenca_13_menos_22"] > slope_limit),
                    ("dispersao_do_comparecimento", passes(turnout_effect, turnout_room)),
                    ("dispersao_da_fatia_entre_turnos", passes(share_effect, rooms["entre_turnos"])),
                    ("dispersao_da_fatia_entre_eleicoes",
                     passes(share_effect, rooms["entre_eleicoes"]))):
                hits.setdefault(test, []).append(bool(hit))
        out["votos_criados"].append({"formato": name, "totais_simulados": totals, "notado": hits,
                                     "notado_a_partir_de": {t: first_noticed(totals, h)
                                                            for t, h in hits.items()}})
        print(json.dumps(out["votos_criados"][-1], ensure_ascii=False), flush=True)

    text = json.dumps(out, ensure_ascii=False, indent=1, default=float)
    a.out.write_text(text + "\n")


if __name__ == "__main__":
    main()
