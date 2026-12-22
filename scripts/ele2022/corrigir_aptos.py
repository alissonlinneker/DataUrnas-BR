#!/usr/bin/env python3
"""Eleitores aptos de 2022 pela eleição de Presidente, sem baixar nada de novo.

A coluna `eleitores_aptos` de data/parquet/secoes.parquet vinha da primeira
eleição listada no BU, e foi corrigida por este script. Onde há voto em trânsito,
a eleição estadual tem menos aptos que a de Presidente e, em parte das seções,
aparece primeiro; o comparecimento, porém, é o da eleição de Presidente. O valor
correto já está nos detalhes das ocorrências A01 (aptos por eleição) de
issues.parquet: 544 é a eleição de Presidente no 1º turno e 545 no 2º.

Imprime em JSON os totais e as comparações publicadas que dependem dessa coluna,
antes e depois da correção. Com --saida, grava uma cópia de secoes.parquet com
`eleitores_aptos` e `pct_abstencao` corrigidos nas seções em que os aptos mudam;
o arquivo lido nunca é alterado.

O Parquet do repositório já está corrigido: sobre ele, "corrigidas" sai vazio e
"antes" é igual a "depois". Para comparar com os valores antigos, use --dados com
uma cópia de data/parquet em que secoes.parquet seja a versão do commit 0c99507
(`git show 0c99507:data/parquet/secoes.parquet`).

Uso:
  python scripts/ele2022/corrigir_aptos.py [--dados /copia/de/data/parquet]
      [--saida /caminho/secoes.parquet]
"""

import argparse
import json
import sys
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "src"))

from dataurnas.database.rows import taxa_abstencao  # noqa: E402

MESMA_SECAO = ("a.turno = 1 AND b.turno = 2 AND a.uf = b.uf AND a.municipio = b.municipio "
               "AND a.zona = b.zona AND a.secao = b.secao")


def carregar(con: duckdb.DuckDBPyConnection, dados: Path) -> None:
    """Create `s`: the sections plus `aptos`, the corrected number of voters."""
    con.execute(f"""
        CREATE TEMP TABLE s AS
        SELECT s.*, COALESCE(p.aptos, s.eleitores_aptos) AS aptos
        FROM '{dados}/secoes.parquet' s
        LEFT JOIN (
            SELECT secao_id,
                   TRY_CAST(regexp_extract(detalhes, '54[45]: (\\d+)', 1) AS INTEGER) AS aptos
            FROM '{dados}/issues.parquet' WHERE codigo = 'A01'
        ) p ON p.secao_id = s.id""")


def linhas(con: duckdb.DuckDBPyConnection, sql: str) -> list[dict]:
    cur = con.execute(sql)
    cols = [d[0] for d in cur.description]
    return [dict(zip(cols, r, strict=True)) for r in cur.fetchall()]


def resumo(con: duckdb.DuckDBPyConnection, dados: Path, coluna: str) -> dict:
    """Published figures that depend on the voters column (`coluna`)."""
    con.execute(f"""
        CREATE OR REPLACE TEMP TABLE pares AS
        WITH v AS (
            SELECT secao_id,
                   COALESCE(SUM(quantidade) FILTER (WHERE codigo_candidato = 13), 0) AS v13,
                   COALESCE(SUM(quantidade) FILTER (WHERE codigo_candidato = 22), 0) AS v22
            FROM read_parquet(['{dados}/votos_t1_a.parquet', '{dados}/votos_t1_b.parquet',
                               '{dados}/votos_t2.parquet'])
            WHERE codigo_cargo = 1 AND eleicao_id IN (544, 545)
              AND tipo_voto IN ('nominal', 'branco', 'nulo')
            GROUP BY 1)
        SELECT CASE WHEN x.v22 > x.v13 AND y.v13 > y.v22 THEN '22 para 13'
                    WHEN x.v13 > x.v22 AND y.v22 > y.v13 THEN '13 para 22'
                    ELSE 'sem virada' END AS grupo,
               a.{coluna} AS a1, b.{coluna} AS a2,
               a.comparecimento AS c1, b.comparecimento AS c2
        FROM s a JOIN s b ON {MESMA_SECAO}
        JOIN v x ON x.secao_id = a.id JOIN v y ON y.secao_id = b.id""")
    return {
        "por_turno": linhas(con, f"""
            SELECT turno, SUM({coluna})::BIGINT AS aptos,
                   SUM(comparecimento)::BIGINT AS comparecimento,
                   ROUND(100.0 * SUM(comparecimento) / SUM({coluna}), 2) AS pct,
                   COUNT(*) FILTER (WHERE comparecimento > {coluna}) AS acima_dos_aptos,
                   COUNT(*) FILTER (WHERE comparecimento = {coluna} AND {coluna} > 0) AS comp_100,
                   COUNT(*) FILTER (WHERE comparecimento >= 0.98 * {coluna}
                                    AND {coluna} > 0) AS comp_98,
                   COUNT(*) FILTER (WHERE comparecimento >= 0.95 * {coluna}
                                    AND {coluna} >= 20) AS comp_95
            FROM s GROUP BY 1 ORDER BY 1"""),
        "uf_2022_x_2026_1t": linhas(con, f"""
            WITH d AS (
                SELECT r.uf, 100.0 * r.comparecimento / r.eleitorado_secoes_totalizadas AS p26,
                       q.p22
                FROM '{dados}/2026/resultado_uf.parquet' r
                JOIN (SELECT uf, 100.0 * SUM(comparecimento) / SUM({coluna}) AS p22
                      FROM s WHERE turno = 1 GROUP BY 1) q USING (uf))
            SELECT uf, ROUND(p22, 2) AS pct_2022, ROUND(p26, 2) AS pct_2026,
                   ROUND(p26 - p22, 2) AS diferenca,
                   CASE WHEN ABS(p26 - p22) < 0.1 THEN 'estável'
                        WHEN p26 > p22 THEN 'subiu' ELSE 'caiu' END AS sentido
            FROM d ORDER BY uf"""),
        "abstencao_por_grupo": linhas(con, """
            SELECT COALESCE(grupo, 'todas') AS grupo, COUNT(*) AS secoes,
                   SUM(c2 - c1)::BIGINT AS comparecimento,
                   SUM((a2 - c2) - (a1 - c1))::BIGINT AS abstencao,
                   ROUND(100.0 * SUM((a2 - c2) - (a1 - c1)) / SUM(a1 - c1), 1) AS variacao_pct,
                   ROUND(100.0 * SUM(a1 - c1) / SUM(a1), 1) AS taxa_1t,
                   ROUND(100.0 * SUM(a2 - c2) / SUM(a2), 1) AS taxa_2t
            FROM pares GROUP BY ROLLUP (grupo) ORDER BY 1"""),
        "entre_turnos": linhas(con, """
            SELECT COUNT(*) FILTER (WHERE a1 <> a2) AS aptos_diferentes FROM pares""")[0],
        "variacao_do_comparecimento": linhas(con, f"""
            WITH d AS (SELECT b.comparecimento / b.{coluna} - a.comparecimento / a.{coluna} AS dp
                       FROM s a JOIN s b ON {MESMA_SECAO}
                       WHERE b.{coluna} >= 50 AND a.{coluna} > 0)
            SELECT COUNT(*) FILTER (WHERE dp <= -0.3) AS queda_30,
                   COUNT(*) FILTER (WHERE dp <= -0.2) AS queda_20,
                   COUNT(*) FILTER (WHERE dp >= 0.2) AS alta_20,
                   COUNT(*) FILTER (WHERE dp >= 0.3) AS alta_30 FROM d""")[0],
    }


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--dados", type=Path, default=ROOT / "data" / "parquet")
    ap.add_argument("--saida", type=Path, help="corrected copy of secoes.parquet")
    a = ap.parse_args()
    if a.saida and a.saida.resolve() == (a.dados / "secoes.parquet").resolve():
        ap.error("--saida não pode ser o próprio secoes.parquet")
    con = duckdb.connect()
    carregar(con, a.dados)
    print(json.dumps({
        "corrigidas": linhas(con, """
            SELECT turno, COUNT(*) AS secoes, SUM(aptos - eleitores_aptos)::BIGINT AS eleitores
            FROM s WHERE aptos <> eleitores_aptos GROUP BY 1 ORDER BY 1"""),
        "antes": resumo(con, a.dados, "eleitores_aptos"),
        "depois": resumo(con, a.dados, "aptos"),
    }, ensure_ascii=False, indent=1))
    if a.saida:
        # Same rounding as rows.py: DuckDB rounds some ties the other way
        con.create_function("taxa_abstencao", taxa_abstencao, ["INTEGER", "INTEGER"], "DOUBLE",
                            null_handling="special")
        con.execute(f"""
            COPY (SELECT * EXCLUDE (aptos) REPLACE (
                      aptos AS eleitores_aptos,
                      CASE WHEN aptos <> eleitores_aptos
                           THEN taxa_abstencao(aptos, comparecimento)::FLOAT
                           ELSE pct_abstencao END AS pct_abstencao)
                  FROM s ORDER BY id) TO '{a.saida}' (FORMAT PARQUET, COMPRESSION ZSTD)""")


if __name__ == "__main__":
    main()
