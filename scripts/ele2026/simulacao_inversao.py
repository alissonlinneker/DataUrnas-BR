#!/usr/bin/env python3
"""How large and how shaped would a fraud have to be to invert the 2026 2nd round?

The official margin is 4,430,191 votes (13 over 22). The smallest change that
inverts it is moving 2,215,096 votes from 13 to 22 (every moved vote changes the
margin by two). This script asks whether a manipulation of that size, applied
to a subset of sections, would leave a visible footprint in the section-level
swing (share of 13 among 13 + 22 in the 2nd round minus the same share in the
1st round), compared with the footprint actually observed.

Method: the published sections are taken as the possibly altered election. In a
chosen subset (random sections, the strongest 13 sections of the 1st round, only
one region, only small sections, or every section) a hypothetical swap from 22 to
13 is undone: 2,215,096 votes go back from 13 to 22, in proportion to the votes
13 has in each section. The result is the election that would have existed before
such an alteration. Two versions are measured:

  - swap only in the 2nd round, with a clean 1st round;
  - the same rate undone in the same sections in both rounds. The swing between
    rounds cancels most of it, so this comparison is blind to that case. The 2022
    by 2026 comparison in poder_deteccao.py covers it.

For each one the script reports the swing dispersion before the swap and the
dispersion of the swap alone. If the swap were independent of the real swing, the
variances would add up, so the clean swing would keep only
sqrt(observed^2 - swap^2); a swap more dispersed than the observed swing does not
fit at all. The counts of sections beyond |z| > 4 and |z| > 6 use the robust scale
(median and MAD) of each scenario, which grows with the swap: they can fall while
the dispersion rises and must not be compared between scenarios.

Input: a Parquet exported from ClickHouse view v_comparacao_t1_t2 with columns
uf, cd_mun, votos_13_t1, votos_22_t1, votos_13_t2, votos_22_t2.

Usage:
  python3 scripts/ele2026/simulacao_inversao.py --entrada t1t2.parquet --saida out.json
"""

from __future__ import annotations

import argparse
import json

import numpy as np
import pandas as pd

NORDESTE = {"al", "ba", "ce", "ma", "pb", "pe", "pi", "rn", "se"}
SUDESTE = {"es", "mg", "rj", "sp"}
SWAP_NEEDED = 2_215_096  # half of the 4,430,191 margin, rounded up
SEED = 20261025


def detection_stats(df: pd.DataFrame) -> dict:
    """Swing statistics used to spot sections with abnormal changes."""
    swing = swing_pp(df)
    resid = swing - swing.groupby(df["cd_mun"]).transform("mean")
    med = resid.median()
    mad = 1.4826 * (resid - med).abs().median()
    z = (resid - med) / mad
    c = resid - resid.mean()
    kurt = float((c**4).mean() / (c**2).mean() ** 2 - 3)
    return {"swing_medio_pp": round(float(swing.mean()), 3),
            "swing_dp_pp": round(float(swing.std()), 3),
            "secoes_z_maior_4": int((z.abs() > 4).sum()),
            "secoes_z_maior_6": int((z.abs() > 6).sum()),
            "curtose_excesso": round(kurt, 2)}


def undo_swap(df: pd.DataFrame, mask: np.ndarray, total: int,
              both_rounds: bool) -> tuple[pd.DataFrame, int] | None:
    """Give back `total` 2nd-round votes from 13 to 22 across the masked sections.

    The votes are proportional to each section's 13 votes. With `both_rounds` the same
    rate is undone in the 1st round of the same sections. Returns None if the subset
    does not hold enough 13 votes."""
    held = float(df["v13_2"].to_numpy(float)[mask].sum())
    if held < total:
        return None
    out = df.copy()
    for t in ("1", "2") if both_rounds else ("2",):
        back = np.where(mask, df[f"v13_{t}"].to_numpy(float), 0.0) * total / held
        out[f"v13_{t}"] = df[f"v13_{t}"] - back
        out[f"v22_{t}"] = df[f"v22_{t}"] + back
    return out, int(round(total))


def swing_pp(df: pd.DataFrame) -> pd.Series:
    """Change of the share of 13 among 13 + 22 between rounds, in percentage points."""
    return 100 * (df["v13_2"] / (df["v13_2"] + df["v22_2"])
                  - df["v13_1"] / (df["v13_1"] + df["v22_1"]))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--entrada", required=True)
    ap.add_argument("--saida", required=True)
    a = ap.parse_args()

    df = pd.read_parquet(a.entrada).rename(columns={
        "votos_13_t1": "v13_1", "votos_22_t1": "v22_1",
        "votos_13_t2": "v13_2", "votos_22_t2": "v22_2"})
    df = df[(df["uf"] != "zz") & (df["v13_1"] + df["v22_1"] > 0)
            & (df["v13_2"] + df["v22_2"] > 0)].reset_index(drop=True)
    n = len(df)
    rng = np.random.default_rng(SEED)
    share1 = df["v13_1"] / (df["v13_1"] + df["v22_1"])
    size = df["v13_2"] + df["v22_2"]

    out = {"secoes": n, "votos_a_mover": SWAP_NEEDED,
           "observado": detection_stats(df),
           "cenarios": []}

    scenarios: list[tuple[str, np.ndarray]] = [("todas as seções (uniforme)", np.ones(n, bool))]
    for frac in (0.5, 0.25, 0.10, 0.05, 0.01):
        m = np.zeros(n, bool)
        m[rng.choice(n, int(n * frac), replace=False)] = True
        scenarios.append((f"{frac:.0%} das seções, sorteadas", m))
    for frac in (0.25, 0.10):
        scenarios.append((f"{frac:.0%} das seções mais favoráveis ao 13 no 1º turno",
                          (share1 >= share1.quantile(1 - frac)).to_numpy()))
    scenarios.append(("só o Nordeste", df["uf"].isin(NORDESTE).to_numpy()))
    scenarios.append(("só o Sudeste", df["uf"].isin(SUDESTE).to_numpy()))
    scenarios.append(("25% menores seções", (size <= size.quantile(0.25)).to_numpy()))

    observed = swing_pp(df)
    for name, mask in scenarios:
        row = {"cenario": name, "secoes_alteradas": int(mask.sum())}
        undone = undo_swap(df, mask, SWAP_NEEDED, both_rounds=False)
        if undone is None:
            row["viavel"] = False
        else:
            clean, moved = undone
            swap_sd = float((observed - swing_pp(clean)).std())
            left = float(observed.var()) - swap_sd**2
            both, _ = undo_swap(df, mask, SWAP_NEEDED, both_rounds=True)
            row.update({"viavel": True, "votos_movidos": moved,
                        "votos_por_secao_alterada": round(moved / mask.sum(), 1),
                        "dp_da_troca_pp": round(swap_sd, 3),
                        "dp_que_sobraria_pp": round(left**0.5, 3) if left >= 0 else None,
                        "so_no_2_turno": detection_stats(clean),
                        "nos_dois_turnos": detection_stats(both)})
        out["cenarios"].append(row)
        print(json.dumps(row, ensure_ascii=False), flush=True)

    with open(a.saida, "w") as f:
        json.dump(out, f, indent=2, ensure_ascii=False)
    print(json.dumps(out["observado"], ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
