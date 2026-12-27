"""Tests for scripts/docs/gerar_ilustracoes.py."""

from __future__ import annotations

import importlib.util
import re
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("gerar_ilustracoes", ROOT / "scripts/docs/gerar_ilustracoes.py")
gerar = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(gerar)


def test_verdict_illustration_lists_every_check_of_the_document():
    text = (ROOT / "docs/veredicto-auditoria-2026.md").read_text(encoding="utf-8")
    numbers = [int(n) for n in re.findall(r"^\| (\d+) \|", text, flags=re.M)]
    assert numbers == list(range(1, len(gerar.VERIFICADO) + 1))


def test_caveat_labels_exist_in_the_check_list():
    # A renamed check would silently get the green mark back
    assert gerar.WITH_CAVEAT <= {label for label, _ in gerar.VERIFICADO}


def test_published_verdict_svg_is_up_to_date():
    svg = (ROOT / "docs/assets/2026-veredicto.svg").read_text(encoding="utf-8")
    assert svg.strip() == gerar.veredicto().strip()


def test_published_certificate_svg_is_up_to_date():
    svg = (ROOT / "docs/assets/2026-certificado-vencido.svg").read_text(encoding="utf-8")
    assert svg.strip() == gerar.certificado_vencido().strip()


def test_recount_illustration_without_difference_keeps_the_published_wording():
    svg = gerar.integridade_t2()
    assert "Três somas dos mesmos votos, o mesmo resultado<" in svg
    assert "Recontagem do RDV por UF: seções recontadas, 0 divergências em todas<" in svg
    assert "As 2 seções do exterior sem RDV tiveram comparecimento 0." in svg


def test_recount_illustration_never_denies_a_difference_in_the_data(monkeypatch):
    read = gerar._json

    def changed(path):
        data = read(path)
        if path.name == "rdv_nacional_resumo.json":
            data["presidente_diverge"] = 3
            data["por_uf"]["ac"]["diverge"], data["por_uf"]["sp"]["diverge"] = 1, 2
            data["totais"]["13"]["rdv"] += 7
            data["sem_rdv"].append("ac/01007/0009/0001")
        return data

    monkeypatch.setattr(gerar, "_json", changed)
    svg = gerar.integridade_t2()
    assert "o mesmo resultado" not in svg
    assert "Três somas dos mesmos votos: diferença de até 7<" in svg
    assert "0 divergências em todas" not in svg
    assert "Recontagem do RDV por UF: seções recontadas, 3 divergências em 2 UFs<" in svg
    assert "seções do exterior sem RDV tiveram comparecimento 0" not in svg


def _coverage_2022(tmp_path, monkeypatch, severities, log_votes=(200, 200, 200)):
    """2022 coverage image for three sections, two of them in the first round."""
    con = duckdb.connect()
    con.execute("CREATE TABLE s AS SELECT * FROM (VALUES (1, 'sp', '2020', ?, 200, '8.26.0.0 - Onça-pintada'), "
                "(1, 'ac', '2015', ?, 200, '8.26.0.0 - Onça-pintada'), (2, 'sp', '2020', ?, 200, NULL)) "
                "t(turno, uf, modelo_urna, votos_log, comparecimento, versao_sw)", list(log_votes))
    con.execute(f"COPY s TO '{tmp_path / 'secoes.parquet'}' (FORMAT PARQUET)")
    con.execute(f"COPY s TO '{tmp_path / 'votos_t1.parquet'}' (FORMAT PARQUET)")
    con.execute("CREATE TABLE i AS SELECT unnest(?) AS severidade", [severities])
    con.execute(f"COPY i TO '{tmp_path / 'issues.parquet'}' (FORMAT PARQUET)")
    con.close()
    monkeypatch.setattr(gerar, "PARQUET", tmp_path)
    return gerar.cobertura_2022()


def test_2022_coverage_states_what_the_base_leaves_out(tmp_path, monkeypatch):
    svg = _coverage_2022(tmp_path, monkeypatch, ["alta"], log_votes=(0, 200, None))
    assert "2 UFs para Presidente, 1º e 2º turnos, sem o exterior; o log de 2 seções não pôde ser lido<" in svg
    assert "Todos os boletins" not in svg and "cobertura completa" not in svg
    assert "Software de votação 8.26.0.0 (Onça-pintada) em 2 de 3 seções; uma sem versão registrada<" in svg


def test_2022_coverage_does_not_mention_logs_when_all_were_read(tmp_path, monkeypatch):
    svg = _coverage_2022(tmp_path, monkeypatch, ["alta"])
    assert "1º e 2º turnos, sem o exterior<" in svg and "não pôde ser lido" not in svg


def test_2022_coverage_draws_the_critical_severity(tmp_path, monkeypatch):
    svg = _coverage_2022(tmp_path, monkeypatch, ["critica", "alta", "alta", "alta"])
    assert ">Crítica<" in svg and ">1 (25,0%)<" in svg
    assert "4 ocorrências: Crítica 1, Alta 3, Média 0, Informativa 0." in svg


def test_covers_follow_the_published_documents():
    # The cover must not drift from the failures document nor from the published counts
    failures = gerar.falhas_de_controle()
    assert [n for n, _, _ in failures] == [1, 2, 5, 3, 4, 6, 7, 8, 11, 12, 14, 15, 16, 9, 10, 13]
    doc = (ROOT / "docs/falhas-de-controle-2026.md").read_text(encoding="utf-8")
    assert gerar.fmt_int(gerar.BUS_CERTIFICADO_VENCIDO) in doc
    assert gerar.PRAZO_VERIFICACAO in doc
    svg = (ROOT / "docs/assets/banner.svg").read_text(encoding="utf-8")
    assert svg.strip() == gerar.banner().strip()
