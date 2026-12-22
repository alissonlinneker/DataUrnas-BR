"""Manual releases by outcome in the log, ratio estimate and the weighted regression."""

import importlib.util
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

_P = Path(__file__).resolve().parents[2] / "scripts" / "ele2026" / "liberacao_manual_amostra.py"
_spec = importlib.util.spec_from_file_location("liberacao_manual_amostra", _P)
L = importlib.util.module_from_spec(_spec)
# The script puts scripts/ele2026 on sys.path, which would shadow the modules of
# the same name in scripts/ele2022 used by other tests.
_path = sys.path[:]
_spec.loader.exec_module(L)
sys.path[:] = _path

NOVA = ("Não encontrou digital coletada em nenhum dos arquivos, "
        "vai salvar a digital em novo arquivo.")
REPETIDA = ("Digital coletada bate com uma digital gravada após o registro inicial de mesário. "
            "Não é possível associar a habilitação a um mesário.")
ID = "Identificador do eleitor digitado pelo mesário"
PEDE, OK = "Solicita digital do mesário", "Eleitor foi habilitado"
VOTO = "O voto do eleitor foi computado"


def _log(*msgs, dia="25/10/2026"):
    return "\n".join(f"{dia} 08:{i // 60:02d}:{i % 60:02d}\tINFO\t01\tVOTA\t{m}\tAA"
                     for i, m in enumerate(msgs))


def test_each_release_is_classified_by_its_own_messages():
    dia = _log(ID, PEDE, NOVA, OK, VOTO,                                   # nobody registered yet
               "Mesário 1 registrado",
               ID, PEDE, "Mesário 1 habilitou o eleitor", OK, VOTO,
               ID, PEDE, REPETIDA, OK, VOTO,
               ID, OK, VOTO,                                               # voter fingerprint
               ID, PEDE, "Habilitação cancelada durante a captura de digital do mesário",
               ID, OK, VOTO)
    anterior = _log(ID, PEDE, NOVA, OK, VOTO, dia="04/10/2026")            # first round in the log
    r = L.contar("\n".join([anterior, dia, dia]), 2)                       # repeated nested log
    assert (r["votos_log"], r["manual_log"], r["com_mesario"]) == (5, 3, 1)
    assert (r["digital_nova"], r["digital_repetida"], r["sem_mensagem"]) == (1, 1, 0)
    assert (r["sem_registro_previo"], r["mesarios_registrados"]) == (1, 1)


def test_ratio_uses_the_section_as_cluster():
    r = L.razao(pd.Series([5, 0, 5, 0]), pd.Series([10, 10, 10, 10]), 10**9)
    assert r["fracao"] == 0.25
    # sd of the residuals (2.5 each) with n - 1: sqrt(4 / 3 * 25) / 40
    assert r["erro_padrao"] == pytest.approx((4 / 3 * 25) ** 0.5 / 40)


def test_regression_recovers_the_slope_inside_the_municipality():
    rng = np.random.default_rng(1)
    n = 4000
    mun = rng.integers(0, 400, n)
    f = rng.normal(size=n) + mun / 100                    # confounded with the municipality
    d = pd.DataFrame({"municipio": mun, "F": f, "y": 0.5 * f + 3 * mun + rng.normal(size=n),
                      "manual_log": rng.integers(1, 30, n), "log_aptos": rng.normal(size=n),
                      "modelo_urna": rng.choice(["UE2020", "UE2022"], n)})
    r = L.regressao(d, "y", ["F"], "municipio", "manual_log")["F"]
    assert r["ic95"][0] < 0.5 < r["ic95"][1]
    assert r["erro_padrao"] < 0.03
    assert L.holm([0.01, 0.04, 0.03]) == pytest.approx([0.03, 0.06, 0.06])
