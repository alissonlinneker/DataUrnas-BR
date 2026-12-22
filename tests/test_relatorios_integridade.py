"""The integrity reports must state what the data says, never a fixed "nothing found"."""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "tests" / "dashboard"))

import integridade_sintetica as sint  # noqa: E402


def _load(name: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / "docs" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# ----------------------------------------------------------------------
# 2026
# ----------------------------------------------------------------------
ALL_FILES_MATCH = ": todo arquivo publicado tem o conteúdo que a urna resumiu e assinou"


def _report_2026(tmp_path, codes: list[str], divergent: bool = False, registry: list[dict] | None = None,
                 change=None) -> tuple[str, str]:
    """Markdown and SVG of the 2026 report for a synthetic audit with these issue codes."""
    folder = sint.gerar(tmp_path / "integridade", divergente=divergent)
    if change is not None:
        df = pd.read_parquet(folder / "secoes.parquet")
        change(df)
        df.to_parquet(folder / "secoes.parquet")
    audit = tmp_path / "auditoria"
    audit.mkdir()
    pd.DataFrame({"secao_id": [f"ac/01007/0009/{i:04d}" for i in range(len(codes))], "codigo": codes,
                  "severidade": ["critica"] * len(codes)}).to_parquet(audit / "issues_2026.parquet")
    if registry:
        (folder / "divergencias.jsonl").write_text(
            "".join(json.dumps(d) + "\n" for d in registry), encoding="utf-8")
    md, svg = tmp_path / "r.md", tmp_path / "r.svg"
    _load("gerar_relatorio_integridade").gerar(
        pasta=folder, res_uf=sint.res_uf_sintetico(), res_mun=pd.DataFrame(), saida_md=md, saida_svg=svg)
    return md.read_text(encoding="utf-8"), svg.read_text(encoding="utf-8")


def _record(category: str, secao: str = "0002") -> dict:
    return {"uf": "ac", "cd_mun": "01007", "zona": "0009", "secao": secao, "categoria": category,
            "arquivo": "o00407-0100700090002-bu.dat", "sha512_assinado": "ab" * 64}


def test_2026_clean_data_keeps_the_published_wording(tmp_path):
    text, _ = _report_2026(tmp_path, ["A04"])
    assert ALL_FILES_MATCH in text
    assert "**Auditoria do BU e do log:** nenhuma ocorrência do grupo 1; ver" in text
    assert ("**Grupo 1 (indício direto de adulteração).** Nenhuma ocorrência de A02, A06, C01, C05 no BU e no "
            "log de 2026: nenhum BU com votos acima dos aptos ou do comparecimento, nenhum comparecimento "
            "diferente entre cargos e nenhum SHA-512 divergente. Na conferência dos arquivos, as categorias do "
            "grupo 1 não têm registro.") in text


def test_2026_group_1_codes_are_reported(tmp_path):
    text, _ = _report_2026(tmp_path, ["C05", "C05", "A04"])
    assert "nenhuma ocorrência do grupo 1" not in text
    assert "**Auditoria do BU e do log:** 2 ocorrências do grupo 1; ver" in text
    group_1 = next(line for line in text.splitlines() if line.startswith("**Grupo 1"))
    assert "C05 (total de votos > eleitores aptos): 2" in group_1
    assert "Nenhuma ocorrência de A02, A06, C01." in group_1
    assert "nenhum BU com votos acima dos aptos" not in group_1


def test_2026_hash_mismatch_is_not_denied_in_the_text(tmp_path):
    text, svg = _report_2026(tmp_path, ["A04"], divergent=True, registry=[_record("hash_diverge")])
    assert ALL_FILES_MATCH not in text
    assert "nenhum SHA-512 divergente" not in text
    group_1 = next(line for line in text.splitlines() if line.startswith("**Grupo 1"))
    assert "SHA-512 diferentes do assinado: 1" in group_1
    assert "C01" not in group_1
    # The registry has a mismatch, not a file that the TSE left out
    assert "não publicado" not in svg and "**1 arquivo assinado pela urna e não publicado**" not in text
    assert "que não alteram o hash" not in text
    assert "| Arquivos assinados e não publicados | 0 |" in text


def test_2026_invalid_signature_counts_as_group_1(tmp_path):
    def invalid(df):
        df.loc[0, "assinatura_valida"] = False

    text, _ = _report_2026(tmp_path, ["A04"], change=invalid)
    group_1 = next(line for line in text.splitlines() if line.startswith("**Grupo 1"))
    assert "assinaturas de urna inválidas: 1" in group_1
    assert "não têm registro" not in group_1


@pytest.mark.parametrize("divergent", [False, True])
def test_2026_missing_file_text_follows_the_section_check(tmp_path, divergent):
    text, _ = _report_2026(tmp_path, ["A04"], divergent=divergent, registry=[_record("arquivo_ausente_tse")])
    assert ("O BU e o log publicados conferem com o que a urna assinou" in text) is not divergent
    assert "**1 arquivo assinado pela urna e não publicado**" in text
    assert "que não alteram o hash de nenhum arquivo publicado" in text


# ----------------------------------------------------------------------
# 2022
# ----------------------------------------------------------------------
FOLDER_2022 = ROOT / "data" / "parquet" / "2022" / "integridade"


def _report_2022(tmp_path, totals: dict | None = None, by_category: dict | None = None,
                 occurrences: dict | None = None, **section) -> str:
    """2022 report from the published summary, with changed counts and a small section table.

    ``section`` overrides columns of the section that has missing files."""
    summary = json.loads((FOLDER_2022 / "resumo.json").read_text(encoding="utf-8"))
    summary["totais"].update(totals or {})
    summary["divergencias_por_categoria"].update(by_category or {})
    summary["ocorrencias_por_categoria"].update(occurrences or {})
    (tmp_path / "resumo.json").write_text(json.dumps(summary), encoding="utf-8")
    for name in ("catalogo_manifest.json", "ocorrencias_publicacao.jsonl"):
        (tmp_path / name).write_bytes((FOLDER_2022 / name).read_bytes())
    missing = {"turno": 1, "secao_id": "1T/ba/33197/0036/0015", "uf": "ba", "cd_mun": "33197", "zona": "0036",
               "secao": "0015", "arquivo": "o00406-3319700360015.rdv", "sha512_assinado": "ab" * 64,
               "categoria": "arquivo_ausente_tse"}
    (tmp_path / "divergencias.jsonl").write_text(json.dumps(missing) + "\n", encoding="utf-8")
    base = {"turno": 1, "uf": "ba", "status_secao": "ok", "no_banco_2022": True, "n_hash_diverge": 0,
            "assinatura_valida": True, "modelo_urna": "UE2020", "motivo": None, "votos_conferem": True}
    rows = [
        {**base, "secao_id": missing["secao_id"], **section},
        {**base, "secao_id": "1T/am/02550/0040/0454", "uf": "am", "no_banco_2022": False,
         "votos_conferem": None},
        {**base, "secao_id": "1T/sp/71072/0001/0001", "uf": "sp", "votos_conferem": None},
        {**base, "secao_id": "1T/sp/71072/0001/0002", "uf": "sp",
         "motivo": "CN do certificado (ueao01) difere do usuário (ueao02)"},
    ]
    pd.DataFrame(rows).to_parquet(tmp_path / "secoes.parquet")
    return _load("gerar_relatorio_integridade_2022").gerar(tmp_path)


def test_2022_clean_data_keeps_the_published_wording(tmp_path):
    text = _report_2022(tmp_path)
    assert ALL_FILES_MATCH in text
    assert "33 ocorrências de publicação**, todas seções presentes no pacote e ausentes do banco" in text
    assert "O arquivo de assinatura dessas seções foi verificado e é válido; o que falta" in text
    assert "Todas foram verificadas normalmente (hash e assinatura); só não há votos" in text
    assert "o hash e a assinatura dessas seções conferem." in text
    assert "(1 seções):** a assinatura é válida; o nome comum" in text


def test_2022_hash_mismatch_is_not_denied_in_the_text(tmp_path):
    text = _report_2022(tmp_path, totals={"hash_diverge": 3}, by_category={"hash_diverge": 3})
    assert "**3 SHA-512 divergentes**" in text
    assert ALL_FILES_MATCH not in text


def test_2022_invalid_signature_is_not_described_as_valid(tmp_path):
    text = _report_2022(tmp_path, assinatura_valida=False, motivo="assinatura inválida")
    assert "foi verificado e é válido; o que falta" not in text
    # The reason is not a certificate name: it goes in its own line
    assert "(1 seções):** a assinatura é válida; o nome comum" in text
    assert "`1T/ba/33197/0036/0015` (assinatura inválida)" in text


@pytest.mark.parametrize("section", [{"no_banco_2022": False}, {"votos_conferem": None}])
def test_2022_sections_without_votes_to_compare_can_still_diverge(tmp_path, section):
    text = _report_2022(tmp_path, n_hash_diverge=1, **section)
    assert ("Todas foram verificadas normalmente" in text) is ("votos_conferem" in section)
    assert ("o hash e a assinatura dessas seções conferem." in text) is ("no_banco_2022" in section)


def test_2022_other_publication_problems_are_named(tmp_path):
    text = _report_2022(tmp_path, occurrences={"entrada_corrompida": 2})
    assert "todas seções presentes no pacote" not in text
    assert "entrada do zip corrompida: 2" in text
