"""What would have to be true for the 2026 runoff winner to be wrong?

Two mechanisms are tested against the published section data, always in both directions
(in favour of 13 and in favour of 22), because the arithmetic does not know candidates:

1. swap: votes move from one candidate to the other inside the urn, turnout unchanged;
2. ghost votes: votes are created for voters who did not show up, turnout goes up.

For each one the script reports how many votes are needed, how many urns that takes at
minimum, the chance that the official integrity test would not meet a changed urn, and what
the change would do to the section data. Nothing here measures the chance that fraud happened.

Usage:
    uv run --no-project --with duckdb --with pandas --with numpy --with pytz \
        python scripts/ele2026/cenarios_inversao.py
"""

import argparse
import json
import math
from pathlib import Path

import duckdb
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
V13, V22 = 64_256_232, 59_826_041
MARGIN = V13 - V22
SWAP = MARGIN // 2 + 1  # smallest swap that reverses the result
GHOSTS = MARGIN + 1  # smallest number of created votes that reverses the result
SECTIONS = 499_207
TEST_URNS, TEST_BIOMETRIC = 648, 51  # integrity test, per round
# Ballots per test urn: the rule asks for 83% to 95% of the electorate; the low end is used.
TEST_FILL = 0.83


def miss_probability(urns: int, changed: int, tested: int) -> float:
    """Chance that a simple random draw of `tested` urns meets none of the `changed` ones."""
    if changed + tested > urns:
        return 0.0
    return math.exp(sum(math.log1p(-changed / (urns - i)) for i in range(tested)))


def fewest_urns(winner_votes: np.ndarray, share: float, needed: int) -> tuple[int, int]:
    """Fewest urns that reach `needed` votes, and the votes taken there.

    Each urn gives at most `share` of the winner's votes, in whole votes (rounded down).
    The minimum starts from the urns that can give the most, not from the average urn.
    """
    take = np.sort(np.floor(np.asarray(winner_votes) * share + 1e-9).astype(np.int64))[::-1]
    total = np.cumsum(take)
    if not len(total) or total[-1] < needed:
        raise ValueError("the urns do not hold enough votes")
    urns = int(np.searchsorted(total, needed)) + 1
    return urns, int(total[urns - 1])


def swap_scenarios(winner_votes: np.ndarray) -> list[dict]:
    """Minimum share of urns for each share of the winner's votes swapped in a changed urn."""
    out = []
    for share in (1.0, 0.5, 0.25, 0.10, 0.05):
        urns, taken = fewest_urns(winner_votes, share, SWAP)
        out.append({
            "parte_dos_votos_do_vencedor_trocada": share,
            "votos_por_urna": round(taken / urns, 1),
            "urnas_minimas": urns,
            "parte_das_urnas": urns / SECTIONS,
            "urnas_se_fossem_medias": math.ceil(SWAP / (share * winner_votes.sum() / SECTIONS)),
            "prob_teste_648_nao_sortear": miss_probability(SECTIONS, urns, TEST_URNS),
            "prob_teste_51_nao_sortear": miss_probability(SECTIONS, urns, TEST_BIOMETRIC),
        })
    return out


def uniform_swap_in_test(mean_electorate: float) -> list[dict]:
    """Changed ballots expected in the test if every urn swapped votes at the needed rate."""
    rate = SWAP / (V22 + SWAP)  # share of the loser's true votes that would have to move
    ballots = TEST_URNS * TEST_FILL * mean_electorate
    return [{"parte_das_cedulas_no_prejudicado": g, "taxa_de_troca": rate,
             "cedulas_no_teste": round(ballots), "trocas_esperadas": round(ballots * g * rate),
             "urnas_com_divergencia": round(
                 TEST_URNS * (1 - math.exp(-ballots / TEST_URNS * g * rate)))}
            for g in (0.05, 0.10, 0.25, 0.40)]


def demean(x: np.ndarray, g: np.ndarray) -> np.ndarray:
    """Subtract the mean of each polling place."""
    n = np.maximum(np.bincount(g), 1)
    return x - (np.bincount(g, weights=x) / n)[g]


def slopes(d_turnout, d13, d22, g) -> dict:
    """Extra votes of each candidate per extra voter, within the same polling place."""
    x = demean(d_turnout, g)
    sxx = float(x @ x)
    out = {}
    for name, y in (("13", d13), ("22", d22)):
        yy = demean(y, g)
        b = float(x @ yy) / sxx
        r = yy - b * x
        out[name] = b
        out[f"ep_{name}"] = math.sqrt(float((r * r) @ (x * x))) / sxx
    out["diferenca_13_menos_22"] = out["13"] - out["22"]
    return out


def ghost_simulation(df, seed: int = 2026) -> list[dict]:
    """Add created votes to the observed data, for each side, and measure the turnout slopes.

    It shows how visible a fraud of this size would be in either direction. In the 10% case
    the absent voters of the chosen sections are not enough, so fewer votes fit.
    """
    rng = np.random.default_rng(seed)
    g = df.g.to_numpy()
    dt = (df.comp_t2 - df.comp_t1).to_numpy(float)
    d13 = (df.v13_t2 - df.v13_t1).to_numpy(float)
    d22 = (df.v22_t2 - df.v22_t1).to_numpy(float)
    absent = (df.aptos_t2 - df.comp_t2).clip(lower=0).to_numpy(float)
    out = [{"cenario": "observado", **slopes(dt, d13, d22, g)}]
    total = GHOSTS * len(df) / SECTIONS
    for name, part in (("todas as seções", 1.0), ("50% das seções", 0.5),
                       ("25% das seções", 0.25), ("10% das seções", 0.10)):
        chosen = rng.random(len(df)) < part
        w = absent * chosen
        lam = np.minimum(total * w / w.sum(), absent)
        k = np.minimum(rng.poisson(lam), absent)
        for who in ("13", "22"):
            a13, a22 = (d13 + k, d22) if who == "13" else (d13, d22 + k)
            out.append({"cenario": name, "a_favor": who, "votos_criados": int(k.sum()),
                        **slopes(dt + k, a13, a22, g)})
    return out


def control_2022(con, data: Path, seed: int = 2026) -> dict:
    """Turnout slopes in 2022 and 2026 for the same sections, within zone and within polling place.

    The polling place of 2022 is taken from the 2026 register (same municipality, zone and
    section). Ghost votes are then added to 2022, the control, to translate a slope
    difference into votes.
    """
    files = {1: f"{data}/votos_t1_a.parquet', '{data}/votos_t1_b.parquet",
             2: f"{data}/votos_t2.parquet"}
    for t, ele in ((1, 544), (2, 545)):
        con.execute(f"""create or replace temp table s22_{t} as
            select s.municipio::int m, s.zona::int z, s.secao::int s, s.eleitores_aptos aptos,
                s.comparecimento c,
                coalesce(sum(v.quantidade) filter (v.codigo_candidato = 13), 0) v13,
                coalesce(sum(v.quantidade) filter (v.codigo_candidato = 22), 0) v22
            from '{data}/secoes.parquet' s
            join read_parquet(['{files[t]}']) v on v.secao_id = s.id
            where s.turno = {t} and v.codigo_cargo = 1 and v.eleicao_id = {ele}
              and v.tipo_voto = 'nominal' group by all""")
    sec = data / "2026/t2/efeito_urna/secoes_2026.parquet"
    df = con.execute(f"""select cd_mun::int m, zona::int z, local_fe_t2 loc,
            b.c - a.c dt22, b.v13 - a.v13 a22, b.v22 - a.v22 b22, b.aptos - b.c abs22,
            comp_t2 - comp_t1 dt26, v13_t2 - v13_t1 a26, v22_t2 - v22_t1 b26
        from '{sec}' x join s22_1 a on (a.m, a.z, a.s) = (x.cd_mun::int, x.zona::int, x.secao::int)
        join s22_2 b on (b.m, b.z, b.s) = (a.m, a.z, a.s)
        where estavel and v13_t1 is not null and v13_t2 is not null and comp_t1 > 0
          and comp_t2 > 0 and a.c > 0 and b.c > 0 and abs(a.aptos - b.aptos) <= 5
          and abs(aptos_t2 - aptos_t1) <= 5
        order by x.uf, a.m, a.z, a.s""").df()  # fixed row order: the seeded draws depend on it
    groups = {"zona": df.groupby(["m", "z"]).ngroup().to_numpy(),
              "local": df.groupby("loc").ngroup().to_numpy()}
    rng = np.random.default_rng(seed)
    absent = df.abs22.clip(lower=0).to_numpy(float)
    out = {"secoes": len(df)}
    for level, g in groups.items():
        cols = {y: [df[f"{c}{y}"].to_numpy(float) for c in ("dt", "a", "b")] for y in ("22", "26")}
        res = {f"20{y}": slopes(*cols[y], g) for y in ("22", "26")}
        res["2022_com_votos_criados"] = []
        for votes in (500_000, 1_000_000, 2_000_000, GHOSTS):
            k = np.minimum(rng.poisson(votes * len(df) / SECTIONS * absent / absent.sum()), absent)
            dt, d13, d22 = cols["22"]
            res["2022_com_votos_criados"].append(
                {"votos_no_pais": votes, **slopes(dt + k, d13 + k, d22, g)})
        out[level] = res
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--data", type=Path, default=ROOT / "data" / "parquet")
    ap.add_argument("--out", type=Path,
                    default=ROOT / "data/parquet/2026/t2/cenarios_inversao.json")
    a = ap.parse_args()
    con = duckdb.connect()
    bu = a.data / "2026/t2/dados_abertos/normalizados/bu_t2.parquet"
    sec = a.data / "2026/t2/efeito_urna/secoes_2026.parquet"
    n, v13, v22, comp, aptos = con.execute(
        f"select count(*), sum(v13), sum(v22), sum(comparecimento), sum(aptos) from '{bu}'").fetchone()
    assert (n, v13, v22) == (SECTIONS, V13, V22)
    full = con.execute(f"""select
        count(*) filter (comparecimento >= 0.95 * aptos),
        sum(v13) filter (comparecimento >= 0.95 * aptos),
        count(*) filter (comparecimento = aptos),
        sum(v13) filter (comparecimento = aptos)
        from '{bu}' where aptos > 0""").fetchone()
    # Same urn section in both rounds, stable electorate, polling places with 2+ sections.
    df = con.execute(f"""select dense_rank() over (order by local_fe_t2) - 1 g,
            v13_t1, v22_t1, comp_t1, v13_t2, v22_t2, comp_t2, aptos_t2
        from '{sec}' where estavel and v13_t1 is not null and v13_t2 is not null
          and comp_t1 > 0 and comp_t2 > 0 and abs(aptos_t2 - aptos_t1) <= 5
        qualify count(*) over (partition by local_fe_t2) > 1
        order by uf, cd_mun, zona, secao""").df()  # fixed row order: the seeded draws depend on it
    winner = con.execute(f"select v13 from '{bu}' where v13 > 0").df().v13.to_numpy()
    out = {
        "necessario": {"margem": MARGIN, "troca": SWAP, "troca_por_secao": SWAP / SECTIONS,
                       "criados": GHOSTS, "criados_por_secao": GHOSTS / SECTIONS},
        "troca": swap_scenarios(winner),
        "troca_uniforme_no_teste": uniform_swap_in_test(aptos / SECTIONS),
        "criados": {
            "ausentes": int(aptos - comp),
            "parte_dos_ausentes": GHOSTS / (aptos - comp + GHOSTS),
            "secoes_com_95pct_ou_mais": full[0], "votos_13_nelas": int(full[1]),
            "secoes_com_100pct": full[2], "votos_13_nelas_100pct": int(full[3] or 0),
            "secoes_na_regressao": len(df),
            "simulacao": ghost_simulation(df),
            "controle_2022": control_2022(con, a.data),
        },
    }
    a.out.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n")
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
