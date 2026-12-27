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


LEU_MR = ("INFO", "GAP", "Aplicativo presente na MR [VOTA - Oficial - 2º Turno]")
ERRO = ("ERRO", "GAP", "Problema ao desmontar a MR")
ABRE_2T = ("INFO", "GAP", "Solicitação ao INIT para executar o aplicativo - ELEIÇÃO OFICIAL SEGUNDO TURNO")
ABRE_TESTE = ("INFO", "GAP", "Solicitação ao INIT para executar o aplicativo - AUTOTESTE")
LIGOU = ("INFO", "GAP", "Versão da aplicação: 10.23.0.0 - Onça-pintada")


def test_starts_of_the_2nd_round_program_with_and_without_the_media():
    mod = _modulo()
    antes, dia = "17/10/2026 10:00:00", "25/10/2026 07:00:00"
    texto = _log((antes, *LIGOU), (antes, *LEU_MR), (antes, *ABRE_TESTE), (antes, *LEU_MR), (antes, *ERRO),
                 (antes, *ABRE_2T), (dia, *LEU_MR), (dia, *LIGOU), (dia, *ABRE_2T))
    # the self-test does not count, and a restart forgets what was read before it
    assert mod.aberturas(texto) == [{"hora": antes, "leu_mr": True, "erro": True},
                                    {"hora": dia, "leu_mr": False, "erro": False}]


def test_sections_without_the_error_on_election_day_are_told_apart():
    mod = _modulo()
    antes, dia = "24/10/2026 10:00:00", "25/10/2026 07:00:00"
    preparo = [(antes, *LIGOU), (antes, *LEU_MR), (antes, *ERRO), (antes, *ABRE_2T)]
    ligada = mod.situacao_sem_erro(_log(*preparo))
    assert ligada == {"erro_antes": True, "motivo": "não reabriu o programa no dia"}
    sem_mr = mod.situacao_sem_erro(_log(*preparo, (dia, *LIGOU), (dia, *ABRE_2T)))
    assert sem_mr == {"erro_antes": True, "motivo": "reabriu no dia sem ler a mídia"}
    contra = mod.situacao_sem_erro(_log((dia, *LIGOU), (dia, *LEU_MR), (dia, *ABRE_2T)))
    assert contra == {"erro_antes": False, "motivo": "leu a mídia no dia e não registrou o erro"}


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
    b = json.loads((DADOS / "amostra_2026_resumo.json").read_text(encoding="utf-8"))["aberturas"]["leu_mr"]
    lidas, com = (f"{n:,}".replace(",", ".") for n in (sum(b.values()), b["com_erro"]))
    assert f"leu essa mídia em {lidas} aberturas do programa de votação e registrou o erro em {com}." in doc
    c = json.loads((DADOS / "sem_erro_resumo.json").read_text(encoding="utf-8"))
    sem, antes = (f"{c[k]:,}".replace(",", ".") for k in ("secoes_sem_linha_de_erro_no_dia", "com_erro_antes"))
    assert f"Das {sem} seções sem nenhuma linha de erro no dia 25/10, {antes} já o tinham registrado antes" in doc
