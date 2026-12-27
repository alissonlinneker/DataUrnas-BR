"""TSE certificate authorities against their own rules, and the saved official documents."""

import base64
import hashlib
import importlib.util
import json
import re
import sys
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[2]
FONTES = ROOT / "docs/fontes-oficiais"


def _modulo():
    caminho = ROOT / "scripts/ele2026/conferir_regras_ac.py"
    spec = importlib.util.spec_from_file_location("conferir_regras_ac", caminho)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def _tabela(**troca):
    base = {"cn": ["u1", "u2"], "ac": ["AC URNA", "AC UE2020"], "serie": ["2e6aed", "2e6aed"],
            "sha256": ["x", "y"]}
    return pd.DataFrame(base | troca)


def test_documentos_oficiais_intactos():
    """The saved copies are evidence: any changed byte must fail."""
    linhas = (FONTES / "SHA256SUMS").read_text(encoding="utf-8").splitlines()
    somas = {nome: soma for soma, nome in (x.split("  ", 1) for x in linhas)}
    salvos = {p.relative_to(FONTES).as_posix() for p in FONTES.glob("*/*") if p.is_file()}
    assert somas and set(somas) == salvos
    for nome, soma in somas.items():
        assert hashlib.sha256((FONTES / nome).read_bytes()).hexdigest() == soma, nome
    registro = json.loads((FONTES / "registro.json").read_text(encoding="utf-8"))
    assert {r["arquivo"]: r["sha256"] for r in registro} == somas


def test_cadeia_ate_a_raiz_e_listas():
    m = _modulo()
    acs = {nome: m.autoridade(nome) for nome in m.CADEIA}
    assert all(a["assinada_pelo_emissor"] and a["lcr"]["assinatura_confere"] for a in acs.values())
    assert acs["AC URNA"]["lcr"]["dias_apos_vencimento_da_ac"] == 71
    assert [r["serie"] for r in acs["AC URNA"]["lcr"]["revogados"]] == ["277c31", "2e6aed", "336095"]
    assert acs["AC RAIZ UE"]["lcr"]["proxima_ate"].startswith("2024-11-03")
    # a key of another authority must not validate the same files, in both algorithms
    assert m.confere(m.ler_ac("acurna"), m.ler_ac("acurnav2")) is False
    assert m.confere(m.ler_ac("acue2022"), m.ler_ac("acraizuev2")) is False


def test_raizes_iguais_ao_resumo_da_lacracao():
    """SHA-512 of the v2 root and AC URNA v2, published by the TSE when the systems were sealed."""
    texto = (ROOT / "data/certificados/README.md").read_text(encoding="utf-8")
    oficial = dict(re.findall(r"\| `(\S+)` \| `([A-Za-z0-9+/=]{80,})` \|", texto))
    for nome in ("acraizuev2", "acurnav2"):
        dados = (FONTES / f"autoridades-certificadoras/{nome}.crt").read_bytes()
        assert base64.b64encode(hashlib.sha512(dados).digest()).decode() == oficial[f"{nome}.cer"]


def test_usados_e_numeros_repetidos():
    m = _modulo()
    a = _tabela()
    assert m.usados(a, {"AC URNA": ["2e6aed"]}) == {"certificados_conferidos": 2, "com_certificado_revogado": ["u1"]}
    assert m.numeros_repetidos(a, _tabela(sha256=["x", "z"]))["com_dois_certificados"] == 1
    with pytest.raises(ValueError, match="no machine number"):
        m.numeros_repetidos(a, _tabela(cn=["u8", "u9"]))


@pytest.mark.parametrize("troca", [
    {"cert_serial": ["0x2e6aed"]}, {"cert_serial": ["02e6aed"]}, {"cert_serial": ["2E:6A"]},
    {"cert_issuer": ["C=BR,CN=AC URNA v9"]}, {"cert_sha256": [None]}])
def test_tabela_que_nao_da_para_conferir_e_erro(tmp_path, troca):
    m = _modulo()
    base = {"cert_subject": ["O=TSE,CN=ueao1"], "cert_issuer": ["C=BR,CN=AC URNA"],
            "cert_serial": ["2e6aed"], "cert_sha256": ["x"]}
    arq = tmp_path / "t.parquet"
    pd.DataFrame(base).to_parquet(arq)
    assert len(m.certificados(arq)) == 1
    pd.DataFrame(base | troca).to_parquet(arq)
    with pytest.raises(ValueError):
        m.certificados(arq)


def test_resultado_publicado():
    r = json.loads((ROOT / "data/parquet/2026/t2/ac_urna_vencida/regras_ac.json").read_text(encoding="utf-8"))
    for turno in ("2026_1t", "2026_2t"):
        assert r["revogados_usados"][turno]["com_certificado_revogado"] == []
        assert r["revogados_usados"][turno]["certificados_conferidos"] > 490_000
    assert r["numeros_2022_e_2026"]["com_dois_certificados"] == 0
    assert r["emitidos_apos_vencimento_2t"]["total"] == 53
    assert r["emitidos_apos_vencimento_2t"]["antes_do_parecer_388"] == 18


def test_data_minima_do_parecer_vem_do_documento_guardado():
    """Opinion 388 (SEI 3756469) is newer than SEI 3750964, whose own file carries this date."""
    m = _modulo()
    pdf = (FONTES / "numeracao-sei/anexos-resolucao-23775-2026-sei-3750964.pdf").read_bytes()
    criado = re.search(rb"CreationDate \(D:(\d{14})-03'00'\)", pdf)[1].decode()
    local = pd.Timestamp(criado).tz_localize("America/Sao_Paulo")
    assert local == pd.Timestamp(m.PARECER_388_DEPOIS_DE)
    assert m.PARECER_388_DEPOIS_DE < m.PDF_EXCECAO
