"""Correction of the 2022 number of eligible voters (scripts/ele2022/corrigir_aptos.py)."""

import importlib.util
from pathlib import Path

import duckdb

SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "ele2022" / "corrigir_aptos.py"


def test_aptos_vem_da_eleicao_de_presidente_registrada_no_a01(tmp_path):
    spec = importlib.util.spec_from_file_location("corrigir_aptos", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    con = duckdb.connect()
    con.execute(f"""COPY (SELECT * FROM (VALUES
        ('1T/a', 1, 200, 235), ('2T/a', 2, 300, 230), ('1T/b', 1, 100, 80))
        t(id, turno, eleitores_aptos, comparecimento))
        TO '{tmp_path}/secoes.parquet' (FORMAT PARQUET)""")
    con.execute(f"""COPY (SELECT * FROM (VALUES
        ('1T/a', 'A01', '{{''aptos_por_eleicao'': {{546: 200, 544: 300}}}}'),
        ('2T/a', 'A01', '{{''aptos_por_eleicao'': {{545: 300, 547: 290}}}}'),
        ('1T/b', 'C06', '{{''reboots'': 1}}'))
        t(secao_id, codigo, detalhes))
        TO '{tmp_path}/issues.parquet' (FORMAT PARQUET)""")
    mod.carregar(con, tmp_path)
    assert con.execute("SELECT id, aptos FROM s ORDER BY id").fetchall() == [
        ("1T/a", 300), ("1T/b", 100), ("2T/a", 300)]
