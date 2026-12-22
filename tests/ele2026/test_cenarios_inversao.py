"""Reversal scenarios: arithmetic, test draw and turnout slopes."""

import importlib.util
import math
from pathlib import Path

import numpy as np
import pytest

_P = Path(__file__).resolve().parents[2] / "scripts" / "ele2026" / "cenarios_inversao.py"
_spec = importlib.util.spec_from_file_location("cenarios_inversao", _P)
C = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(C)


def test_smallest_amounts_reverse_the_result():
    assert C.V13 - C.SWAP < C.V22 + C.SWAP
    assert C.V13 - (C.SWAP - 1) > C.V22 + (C.SWAP - 1)
    assert C.V13 - C.GHOSTS < C.V22 <= C.V13 - (C.GHOSTS - 1)


def test_miss_probability_matches_the_exact_draw():
    exact = math.comb(90, 5) / math.comb(100, 5)
    assert math.isclose(C.miss_probability(100, 10, 5), exact)
    assert C.miss_probability(10, 6, 5) == 0.0


def test_fewest_urns_starts_from_the_largest_and_takes_whole_votes():
    votes = np.array([1, 1, 1, 1, 9, 5])  # average of 3: 14 votes would take 5 average urns
    assert C.fewest_urns(votes, 1.0, 14) == (2, 14)
    assert C.fewest_urns(votes, 0.5, 6) == (2, 6)  # 4 + 2, not 4.5 + 2.5
    with pytest.raises(ValueError, match="enough votes"):
        C.fewest_urns(votes, 0.5, 7)


def test_slopes_see_votes_created_for_one_side():
    rng = np.random.default_rng(1)
    g = np.repeat(np.arange(4000), 5)
    real = rng.normal(0, 6, g.size)
    d13, d22 = real / 2, real / 2
    ghosts = rng.poisson(9, g.size)
    clean = C.slopes(real, d13, d22, g)
    fraud = C.slopes(real + ghosts, d13 + ghosts, d22, g)
    assert abs(clean["diferenca_13_menos_22"]) < 1e-9
    assert fraud["diferenca_13_menos_22"] > 0.1
