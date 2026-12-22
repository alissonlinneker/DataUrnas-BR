"""ClickHouse views and references with a small data set.

Needs the ``clickhouse`` binary in PATH (``clickhouse local``, no server); skipped without it.
"""

from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq
import pytest

CH = Path(__file__).resolve().parents[2] / "scripts" / "ch"
SCHEMA = (CH / "schema.sql").read_text(encoding="utf-8")
CLICKHOUSE = shutil.which("clickhouse")

pytestmark = pytest.mark.skipif(not CLICKHOUSE, reason="clickhouse não instalado")

# Section 0001: the package received first was counted by the TSE; the status is only in the last aux.json.
# 0002: no package counted yet. 0003: turnout zero in both rounds. 0004: not in the first round.
DATA = """
INSERT INTO dataurnas.bu_secao (uf, cd_mun, zona, secao, sha512, hash, st_hash, recebimento, comparecimento) VALUES
    ('sp', '71072', '0001', '0001', 'a1', 'p1', 'Recebido', '2026-10-25 18:00:00', 30),
    ('sp', '71072', '0001', '0001', 'a2', 'p2', 'Recebido', '2026-10-25 19:00:00', 9),
    ('sp', '71072', '0001', '0002', 'b1', 'p1', 'Recebido', '2026-10-25 18:00:00', 5),
    ('sp', '71072', '0001', '0002', 'b2', 'p2', 'Recebido', '2026-10-25 19:00:00', 6),
    ('sp', '71072', '0001', '0003', 'c1', 'p1', 'Totalizado', '2026-10-25 18:00:00', 0),
    ('sp', '71072', '0001', '0004', 'd1', 'p1', 'Totalizado', '2026-10-25 18:00:00', 7);
INSERT INTO dataurnas.aux_versoes (uf, cd_mun, zona, secao, sha512_aux, idx_hash, hash, st_hash) VALUES
    ('sp', '71072', '0001', '0001', 'x1', 1, 'p1', 'Recebido'),
    ('sp', '71072', '0001', '0001', 'x2', 1, 'p1', 'Totalizado'),
    ('sp', '71072', '0001', '0001', 'x2', 2, 'p2', 'Recebido');
INSERT INTO dataurnas.bu_votos (uf, cd_mun, zona, secao, sha512_bu, tipo_voto, numero, votos) VALUES
    ('sp', '71072', '0001', '0001', 'a1', 'nominal', 13, 20), ('sp', '71072', '0001', '0001', 'a1', 'nominal', 22, 10),
    ('sp', '71072', '0001', '0001', 'a2', 'nominal', 22, 9), ('sp', '71072', '0001', '0002', 'b1', 'branco', 0, 5),
    ('sp', '71072', '0001', '0002', 'b2', 'nominal', 22, 6), ('sp', '71072', '0001', '0004', 'd1', 'nominal', 22, 7);
INSERT INTO dataurnas.ref_secoes_2026_t1 (uf, cd_mun, zona, secao, status, aptos, comparecimento) VALUES
    ('sp', '71072', '0001', '0001', 'ok', 40, 12), ('sp', '71072', '0001', '0002', 'ok', 40, 3),
    ('sp', '71072', '0001', '0003', 'ok', 40, 0), ('sp', '71072', '0001', '0005', 'agregada', NULL, NULL);
INSERT INTO dataurnas.ref_votos_2026_t1 (uf, cd_mun, zona, secao, tipo_voto, numero, votos) VALUES
    ('sp', '71072', '0001', '0001', 'nominal', 22, 12), ('sp', '71072', '0001', '0002', 'nulo', 0, 3);
"""


def _query(tmp_path: Path, script: str, select: str) -> list[dict]:
    """Rows of ``select`` after running ``script`` in a new local database."""
    r = subprocess.run([CLICKHOUSE, "local", "--path", str(tmp_path / "ch")], cwd=tmp_path, text=True,
                       input=f"{script}\n{select} FORMAT JSONEachRow;", capture_output=True, timeout=120)
    assert r.returncode == 0, r.stderr
    return [json.loads(line) for line in r.stdout.splitlines()]


def test_current_bu_is_the_counted_package_then_the_last_received(tmp_path):
    rows = _query(tmp_path, SCHEMA + DATA, "SELECT secao, sha512 FROM dataurnas.v_bu_ultima ORDER BY secao")
    assert [(r["secao"], r["sha512"]) for r in rows] == [
        ("0001", "a1"), ("0002", "b2"), ("0003", "c1"), ("0004", "d1")]


def test_section_without_votes_stays_in_the_round_views(tmp_path):
    rows = _query(tmp_path, SCHEMA + DATA, "SELECT 't2' AS t, secao, toInt32(total) AS n FROM "
                  "dataurnas.v_votos_t2_secao UNION ALL SELECT 't1', secao, toInt32(total) FROM "
                  "dataurnas.v_votos_t1_secao")
    assert sorted((r["t"], r["secao"], r["n"]) for r in rows) == [
        ("t1", "0001", 12), ("t1", "0002", 3), ("t1", "0003", 0),
        ("t2", "0001", 30), ("t2", "0002", 6), ("t2", "0003", 0), ("t2", "0004", 7)]


def test_section_without_votes_counts_in_the_official_comparison(tmp_path):
    rows = _query(tmp_path, SCHEMA + DATA,
                  "SELECT toInt32(secoes_bu) AS n FROM dataurnas.v_bu_municipio_x_oficial")
    assert rows == [{"n": 4}]


def test_round_comparison_has_only_sections_of_both_rounds(tmp_path):
    rows = _query(tmp_path, SCHEMA + DATA, "SELECT secao, lider_t1, lider_t2, toInt32(virada) AS v "
                  "FROM dataurnas.v_comparacao_t1_t2 ORDER BY secao")
    assert [tuple(r.values()) for r in rows] == [
        ("0001", "22", "13", 1), ("0002", "empate", "22", 0), ("0003", "empate", "empate", 0)]


def test_2022_unread_log_is_null_and_old_table_is_upgraded(tmp_path):
    base = {"turno": 1, "uf": "sp", "regiao": "sudeste", "municipio": "71072", "zona": "0001",
            "modelo_urna": "2020", "tipo_urna": "secao", "versao_sw": "8.26.0.0", "fuso_offset": 0,
            "emissao": "", "eleitores_aptos": 300, "comparecimento": 200, "comp_biometrico": 190,
            "is_reserva": False, "n_issues": 0, "hora_abertura": "02/10/2022 08:00:00",
            "hora_encerramento": "02/10/2022 17:00:00"}
    rows = [
        {**base, "secao": "0001", "votos_log": 200, "reboots": 0, "duracao_min": 540},
        {**base, "secao": "0002", "votos_log": 200, "reboots": 2, "duracao_min": 541},
        {**base, "secao": "0003", "votos_log": 0, "reboots": 0, "duracao_min": None,
         "hora_abertura": None, "hora_encerramento": None},
        {**base, "secao": "0004", "votos_log": 0, "reboots": 0, "duracao_min": 540, "comparecimento": 0},
    ]
    folder = tmp_path / "ref" / "2022"
    folder.mkdir(parents=True)
    pq.write_table(pa.Table.from_pylist(rows), folder / "secoes.parquet")
    sql = (CH / "referencias.sql").read_text(encoding="utf-8")
    load = sql[sql.index("TRUNCATE TABLE IF EXISTS dataurnas.ref_secoes_2022;"):
               sql.index("TRUNCATE TABLE IF EXISTS dataurnas.ref_votos_2022;")]
    # The table of a server created with the old schema, with data, then the schema applied again
    start = SCHEMA.index("CREATE TABLE IF NOT EXISTS dataurnas.ref_secoes_2022")
    create = SCHEMA[start:SCHEMA.index(";", start) + 1]
    old = ("DROP TABLE dataurnas.ref_secoes_2022;" + create.replace("Nullable(Int32)", "Int32")
           + "INSERT INTO dataurnas.ref_secoes_2022 (turno, reboots) VALUES (1, 3);")
    got = _query(tmp_path, SCHEMA + old + SCHEMA + load,
                 "SELECT secao, reboots, duracao_min FROM dataurnas.ref_secoes_2022 ORDER BY secao")
    assert [tuple(r.values()) for r in got] == [
        ("0001", 0, 540), ("0002", 2, 541), ("0003", None, None), ("0004", 0, 540)]
