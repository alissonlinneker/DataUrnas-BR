"""Statistical studies of 2026: rules that published numbers depend on."""

import importlib.util
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd
import pytest

DIR = Path(__file__).resolve().parents[2] / "scripts" / "ele2026"


def load(name):
    spec = importlib.util.spec_from_file_location(name, DIR / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# --- order of arrival -----------------------------------------------------
def tied_sections():
    """2,000 sections in the same second, 20 per municipality, listed by municipality."""
    return pd.DataFrame({
        "envio": pd.Timestamp("2022-10-30 17:01:00"), "uf": "ba",
        "cd_mun": np.repeat([f"{m:05d}" for m in range(100)], 20),
        "zona": "0001", "secao": [f"{s:04d}" for s in range(2000)], "v13": 1, "v22": 1})


def test_ties_are_drawn_and_not_listed_by_municipality():
    order = load("ordem_envio")
    df = tied_sections()
    a, b = order.ordenar(df), order.ordenar(df.sample(frac=1, random_state=3))
    pd.testing.assert_frame_equal(a, b)  # the draw does not depend on the input order
    assert order.forma_da_curva(df)["mesmo_municipio_que_a_anterior_pct"] > 90
    assert order.forma_da_curva(a)["mesmo_municipio_que_a_anterior_pct"] < 5


def test_time_still_rules_the_order():
    order = load("ordem_envio")
    df = tied_sections()
    df.loc[df.index % 2 == 0, "envio"] += pd.Timedelta(seconds=1)
    assert order.ordenar(df)["envio"].is_monotonic_increasing


# --- swap undone in one or both rounds ------------------------------------
def sections(n=4000, seed=1):
    rng = np.random.default_rng(seed)
    p = rng.uniform(0.3, 0.7, n)
    v1, v2 = rng.integers(150, 300, n), rng.integers(150, 300, n)
    a1, a2 = rng.binomial(v1, p), rng.binomial(v2, p)
    return pd.DataFrame({"cd_mun": np.repeat(np.arange(n // 20), 20), "v13_1": a1, "v22_1": v1 - a1,
                         "v13_2": a2, "v22_2": v2 - a2})


def test_swap_in_both_rounds_cancels_out_in_the_change_between_rounds():
    sim = load("simulacao_inversao")
    df = sections()
    mask = np.arange(len(df)) % 4 == 0
    one, moved = sim.undo_swap(df, mask, 30_000, both_rounds=False)
    both, _ = sim.undo_swap(df, mask, 30_000, both_rounds=True)
    assert moved == 30_000
    assert df["v13_2"].sum() - one["v13_2"].sum() == pytest.approx(30_000)
    assert (one["v13_1"] == df["v13_1"]).all() and (both["v13_1"] < df["v13_1"]).any()
    seen = sim.swing_pp(df).std()
    assert sim.swing_pp(one).std() > 1.5 * seen
    assert sim.swing_pp(both).std() == pytest.approx(seen, rel=0.1)
    assert sim.undo_swap(df, mask, 10**7, both_rounds=False) is None


# --- votes without fingerprint --------------------------------------------
def test_2022_voters_released_by_hand_count_as_without_fingerprint():
    bio = load("sem_biometria_probabilidade")
    # AM 98515/0047/0022: 203 voters, 202 with a record, 191 of them released by hand
    d = pd.DataFrame({"comp_1": [203], "bio_1": [202], "lib_1": [191]})
    assert bio.non_digital_2022(d, "1").tolist() == [192]


def test_equal_injection_everywhere_is_invisible_to_the_vote_split():
    bio = load("sem_biometria_probabilidade")
    rng = np.random.default_rng(2)
    n = 6000
    df = pd.DataFrame({"cd_mun": np.repeat(np.arange(n // 30), 30), "aptos_2": 400, "comp_2": 300,
                       "sem_bio_1": 20, "hab_biog_1": 20})
    extra_nd, dd = rng.poisson(5, n), rng.poisson(10, n)
    df["sem_bio_2"], df["hab_biog_2"], df["dd"] = 20 + extra_nd, 20, dd
    won = rng.binomial(extra_nd + dd, 0.6)
    df["v13_1"], df["v22_1"] = 100, 100
    df["v13_2"], df["v22_2"] = 100 + won, 100 + extra_nd + dd - won
    df["nd_1"] = df["sem_bio_1"] + df["hab_biog_1"]

    def lower_bound(idx, k):
        sim, added = bio.inject(df, idx, k)
        return added, bio.vote_split(sim, "dnd", "dd", 40, np.random.default_rng(0))["ic95_diferenca"][0]

    everywhere, unseen = lower_bound(np.arange(n), 9)
    some, seen = lower_bound(np.arange(0, n, 5), 9)
    assert everywhere == 9 * n and unseen < 0.02
    assert some == 9 * n // 5 and seen > 0.05


def test_injection_never_passes_the_absent_voters():
    bio = load("sem_biometria_probabilidade")
    df = pd.DataFrame({"aptos_2": [100, 100], "comp_2": [98, 50], "sem_bio_1": 0, "hab_biog_1": 0,
                       "sem_bio_2": 0, "hab_biog_2": 0, "nd_1": 0, "v13_2": 10})
    sim, added = bio.inject(df, np.array([0, 1]), 5)
    assert added == 7 and sim["comp_2"].tolist() == [100, 55]


def test_robust_spread_ignores_a_few_clipped_sections():
    bio = load("sem_biometria_probabilidade")
    z = np.concatenate([np.random.default_rng(0).normal(size=100_000), [-900.0] * 3])
    out = bio.tail_stats(z)
    assert out["dp_z"] > 3 and out["dp_z_robusto"] == pytest.approx(1, abs=0.02)


# --- digits ---------------------------------------------------------------
def test_digit_summary_can_fail_with_960_simulations():
    pytest.importorskip("scipy")
    forense = load("forense_estatistica")
    floor = 1 / 961
    flagged = forense.resumo_p(np.r_[[floor] * 12, np.linspace(0.05, 1, 42)])
    assert flagged["p_emp_min"] == pytest.approx(0.00104) and flagged["p_emp_bh_05"] >= 12
    clean = forense.resumo_p(np.linspace(0.02, 1, 54))
    assert clean["p_emp_lt_01"] == 0 and clean["p_emp_bh_05"] == 0


# --- web BU against signed BU ---------------------------------------------
def test_web_biometric_field_is_compared_with_the_release_by_year_of_birth():
    confronto = load("confronto_dados_abertos")
    con = duckdb.connect()
    con.execute("""
        create table bweb as select * from (values
          (1, 'ac', '1', '1', '1', 7), (1, 'ac', '1', '1', '2', 9), (1, 'zz', '1', '1', '3', 0))
          t(turno, uf, cd_mun, zona, secao, biom_sem_habilitacao);
        create table bu_ok as select * from (values
          (1, 'ac', '1', '1', '1', 7), (1, 'ac', '1', '1', '2', 8), (1, 'zz', '1', '1', '3', null))
          t(turno, uf, cd_mun, zona, secao, habilitados_biografia)""")
    assert con.execute(confronto.SQL_BWEB_BIOMETRIA).fetchall() == [(1, 2, 1, 1, 16, 15, 1)]
    for sql in (confronto.SQL_BU_T1, confronto.SQL_BU_T2):
        assert "habilitados_biografia" in sql


# --- electorate against population ----------------------------------------
def test_effect_of_the_electorate_ratio_vanishes_at_equal_size():
    el = load("eleitorado_populacao")
    rng = np.random.default_rng(5)
    log_pop = rng.normal(9, 1, 3000)
    df = pd.DataFrame({"uf": rng.choice(["ba", "sp"], 3000), "pop_total": np.exp(log_pop),
                       "razao": 1.9 - 0.1 * log_pop + rng.normal(0, 0.05, 3000),
                       "swing_13_pp": log_pop + rng.normal(0, 1, 3000)})
    alone, _ = el.ratio_effect(df, with_size=False)
    at_size, error = el.ratio_effect(df, with_size=True)
    assert alone < -5 and abs(at_size) < 3 * error


# --- power by shape of alteration -----------------------------------------
def test_spread_splits_the_change_by_level():
    power = load("poder_deteccao")
    df = pd.DataFrame({"uf": ["ba"] * 4 + ["sp"] * 4, "cd_mun": ["1", "1", "2", "2", "3", "3", "4", "4"]})
    only_uf = power.spread([1, 1, 1, 1, 3, 3, 3, 3], df)
    assert only_uf == {"secao_no_municipio": 0, "municipio_na_uf": 0, "uf": 1}
    only_sections = power.spread([1, -1] * 4, df)
    assert only_sections == {"secao_no_municipio": 1, "municipio_na_uf": 0, "uf": 0}


def test_room_is_what_the_floor_leaves():
    power = load("poder_deteccao")
    assert power.room(5, 0, 3) == 4
    assert power.room(3, 0, 5) == 0


def test_swap_in_both_rounds_is_seen_only_against_the_previous_election(monkeypatch):
    power = load("poder_deteccao")
    monkeypatch.setattr(power, "SWAP", 30_000)
    df = sections().assign(uf="ba")
    weight = (np.arange(len(df)) % 4 == 0).astype(float)
    effect = power.swap_effect(df, weight, both=True)
    rounds = power.spread(effect["entre_turnos"], df)["secao_no_municipio"]
    elections = power.spread(effect["entre_eleicoes"], df)["secao_no_municipio"]
    assert elections > 5 * rounds
    assert power.swap_effect(df, weight * 0 + (np.arange(len(df)) == 0), both=False) is None


def test_created_votes_reach_the_total_and_respect_absences():
    power = load("poder_deteccao")
    df = pd.DataFrame({"aptos_2": np.full(1000, 100), "comp_2": np.r_[np.full(500, 99), np.full(500, 50)]})
    k = power.ghosts(df, np.ones(1000), 5_500, np.random.default_rng(0))
    assert k.sum() == pytest.approx(5_500, rel=0.02)
    assert (k <= df["aptos_2"] - df["comp_2"]).all()


def test_a_total_counts_as_noticed_only_if_larger_ones_are_too():
    power = load("poder_deteccao")
    assert power.first_noticed([1, 2, 3], [True, False, True]) == 3
    assert power.first_noticed([1, 2, 3], [False, True, True]) == 2
    assert power.first_noticed([1, 2, 3], [True, True, False]) is None
