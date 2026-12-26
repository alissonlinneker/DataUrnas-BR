"""Result media failures of the 2nd round of 2026: the reading rule and the published list."""

import csv
import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DADOS = ROOT / "data/parquet/2026/t2/midia_resultado"


def _modulo():
    caminho = ROOT / "scripts/ele2026/midia_resultado_t2.py"
    spec = importlib.util.spec_from_file_location("midia_resultado_t2", caminho)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def _log(*linhas):
    return "\n".join("\t".join((hora, nivel, "01805079", app, texto, "0" * 16))
                     for hora, nivel, app, texto in linhas)


MODELO = ("25/10/2026 07:00:00", "INFO", "GAP", "Identificação do Modelo de Urna: UE2015")
FALHA = ("25/10/2026 07:07:56", "ERRO", "GAP", "Iniciando aplicativo | Falha na execução do aplicativo.")
WHAT = ("25/10/2026 07:07:56", "WHAT", "GAP", "WHAT: IInterfaceInit::DesmontarMRSemDesabilitar():190:7242")
ABRIU = ("25/10/2026 07:14:33", "INFO", "VOTA", "Iniciando aplicação - Oficial - 2º turno")


def test_bloqueio_reads_model_failure_and_reopening():
    mod = _modulo()
    b = mod.bloqueio(_log(MODELO, FALHA, WHAT, ABRIU))
    assert b == {"modelo": "UE2015", "falha": FALHA[0], "abriu": ABRIU[0]}
    assert mod.resumo([b])["segundos_ate_abrir"]["mediana"] == 397


def test_plain_unmount_error_is_not_a_blocked_start():
    mod = _modulo()
    comum = ("25/10/2026 07:07:33", "ERRO", "GAP", "Problema ao desmontar a MR")
    assert mod.bloqueio(_log(MODELO, comum, ABRIU)) is None
    outro_dia = tuple([WHAT[0].replace("25/10", "17/10"), *WHAT[1:]])
    assert mod.bloqueio(_log(MODELO, FALHA, outro_dia, ABRIU)) is None


def test_published_list_matches_its_summary_and_the_document():
    with (DADOS / "bloqueios.csv").open(encoding="utf-8") as f:
        linhas = list(csv.DictReader(f))
    r = json.loads((DADOS / "bloqueios_resumo.json").read_text(encoding="utf-8"))
    assert _modulo().resumo(linhas) == r
    assert r["secoes"] == len({(x["uf"], x["cd_mun"], x["zona"], x["secao"]) for x in linhas}) == 212
    assert r["por_modelo"] == {"UE2015": 206, "UE2013": 6}
    a = json.loads((DADOS / "amostra_2022_resumo.json").read_text(encoding="utf-8"))
    assert a["logs"] == a["leram_vota_na_mr"] and a["com_erro_ao_desmontar"] == 0
    doc = (ROOT / "docs/falhas-de-controle-2026.md").read_text(encoding="utf-8")
    milhar = f"{a['logs']:,}".replace(",", ".")
    assert "UE2015 (206) ou UE2013 (6)" in doc and f"Em {milhar} logs do 2º turno de 2022" in doc
