"""Programs refused by the machine on election day: log reading and published list."""

import csv
import importlib.util
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
DIA = "04/10/2026"


@pytest.fixture(scope="module")
def mod():
    spec = importlib.util.spec_from_file_location(
        "falhas_assinatura_programa", ROOT / "scripts/ele2026/falhas_assinatura_programa.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def _log(*linhas):
    return "\n".join("\t".join((f"{dia} {hora}", nivel, urna, app, texto, "0" * 16))
                     for dia, hora, nivel, urna, app, texto in linhas)


MODELO = (DIA, "06:00:00", "INFO", "01", "GAP", "Identificação do Modelo de Urna: UE2022")
ERRO = (DIA, "06:23:28", "ERRO", "01", "GAP",
        "Inicialização do aplicativo | Validando assinaturas (9336) | Erro na verificação de integridade do "
        "sistema. Desligue a urna e faça uma nova carga.")
WHAT = (DIA, "06:23:28", "WHAT", "01", "GAP",
        "WHAT: ValidaAssinaturas() - Falha ao validar assinatura TSE | pacote: (/uenux/lib/avusrlib.vst) | Erro")
PASSOU = (DIA, "06:26:40", "INFO", "01", "GAP",
          "Verificação de assinatura - Etapa [22] - [/uenux/lib/avusrlib.vst] - [SUCESSO]")
PRONTA = (DIA, "07:00:01", "INFO", "01", "VOTA", "Urna pronta para receber votos")
VOTO = (DIA, "08:01:00", "INFO", "01", "VOTA", "O voto do eleitor foi computado")


def test_machine_restarted_without_the_load_it_asked_for(mod):
    (f,) = mod.falhas(_log(MODELO, ERRO, WHAT, PASSOU, PRONTA, VOTO, VOTO), DIA)
    assert f["item"] == "/uenux/lib/avusrlib.vst" and f["modelo"] == "UE2022" and f["ocorrencias"] == 1
    assert f["instrucao"] == "Desligue a urna e faça uma nova carga."
    assert (f["trocou_urna"], f["nova_carga"], f["passou_depois"]) == (False, False, True)
    assert f["pronta_depois"] == f"{DIA} 07:00:01" and f["votos_depois"] == 2


def test_replaced_machine_and_older_lines_are_told_apart(mod):
    carga = ("24/09/2026", "16:55:00", "INFO", "02", "SCUE", "Iniciando aplicação - 1º turno")
    outra = (DIA, "07:30:00", "INFO", "02", "VOTA", "Urna pronta para receber votos")
    vota = (DIA, "06:30:00", "ERRO", "01", "GAP",
            "GAP erro 73 | Validação do VOTA | Erro verificando assinatura do arquivo /uenux/bin/vota.of em "
            "/uenux/bin/avusrbinof.vst. Desligue a urna e faça a sua substituição.")
    (f,) = mod.falhas(_log(MODELO, vota, carga, outra), DIA)
    assert f["item"] == "/uenux/bin/vota.of" and f["instrucao"] == "Desligue a urna e faça a sua substituição."
    assert (f["trocou_urna"], f["nova_carga"], f["passou_depois"]) == (True, False, False)
    assert mod.falhas(_log(MODELO, ERRO, WHAT), "25/10/2026") == []   # only election day counts


def test_same_media_refused_and_then_accepted(mod):
    def mr(hora, serie):
        return (DIA, hora, "INFO", "01", "GAP", f"Número de série da MR: {serie}")
    recusa = (DIA, "06:42:20", "ERRO", "01", "GAP",
              "GAP erro 73 | Validação do VOTA | Erro verificando assinatura do arquivo turno2.jez em "
              "/dsk/mr/turno2.vsc. Desligue a urna, insira uma nova mídia de resultado de 2º turno e tente novamente.")
    (f,) = mod.falhas(_log(MODELO, mr("06:42:12", "181599F2"), recusa, mr("06:56:16", "181599F2"), PRONTA), DIA)
    assert f["item"] == "turno2.jez" and f["mr_recusada"] == f["mr_aceita"] == "181599F2"


def test_published_list_matches_the_national_count(mod):
    linhas = list(csv.DictReader((mod.SAIDA / "falhas.csv").open(encoding="utf-8")))
    assert list(linhas[0]) == mod.CAMPOS
    for turno in mod.DIA:
        assert sum(int(x["ocorrencias"]) for x in linhas if x["turno"] == str(turno)) == mod.esperadas(turno)
