"""A base de 2022 distribuída deve usar o fuso de Fernando de Noronha."""

from pathlib import Path

import duckdb
import pytest

from dataurnas.analyzer.timezones import get_tz_offset

PARQUET = Path(__file__).resolve().parents[1] / "data" / "parquet"


@pytest.fixture(scope="module")
def con():
    con = duckdb.connect()
    for tabela in ("secoes", "issues"):
        arquivo = (PARQUET / f"{tabela}.parquet").as_posix()
        con.execute(f"CREATE VIEW {tabela} AS SELECT * FROM read_parquet('{arquivo}')")
    yield con
    con.close()


def test_secoes_de_noronha_usam_o_fuso_local(con):
    linhas = con.execute(
        "SELECT DISTINCT fuso_offset FROM secoes WHERE municipio = '30015'"
    ).fetchall()
    assert linhas == [(get_tz_offset("pe", "30015"),)]


def test_noronha_sem_a04_antes_das_9h30_locais(con):
    falsos = con.execute(
        """SELECT COUNT(*) FROM issues i JOIN secoes s ON s.id = i.secao_id
           WHERE s.municipio = '30015' AND i.codigo = 'A04'
             AND substr(s.hora_abertura, 12, 5) <= '09:30'"""
    ).fetchone()[0]
    assert falsos == 0


def test_contadores_das_secoes_de_noronha_batem_com_as_ocorrencias(con):
    divergentes = con.execute(
        """SELECT s.id FROM secoes s LEFT JOIN issues i ON i.secao_id = s.id
           WHERE s.municipio = '30015'
           GROUP BY s.id, s.n_issues, s.has_issues
           HAVING s.n_issues <> COUNT(i.codigo) OR s.has_issues <> (COUNT(i.codigo) > 0)"""
    ).fetchall()
    assert divergentes == []
