"""Equivalência das análises com tabelas agregadas (agg_*) e as consultas antigas.

Um banco sintético pequeno, com o schema dos Parquet distribuídos, é montado
duas vezes: com as tabelas agregadas (como faz ``scripts/build_db.py``) e sem
elas (o dashboard cai na fonte bruta equivalente). Cada função otimizada é
comparada com a versão antiga congelada em ``legacy_analysis.py`` para vários
conjuntos de filtros, inclusive filtros que os cubos não cobrem (município).
"""

from __future__ import annotations

import math
import re
import sys
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import legacy_analysis as legacy  # noqa: E402

from dataurnas.dashboard import aggregates  # noqa: E402
from dataurnas.dashboard import analysis as novo  # noqa: E402
from dataurnas.dashboard.filters import Filters  # noqa: E402
from dataurnas.database import metadados  # noqa: E402

SCHEMA = ROOT / "data" / "parquet" / "schema.sql"

pytestmark = pytest.mark.skipif(not SCHEMA.exists(), reason="schema.sql dos Parquet ausente")

UFS = {"sp": "sudeste", "mg": "sudeste", "ba": "nordeste", "ac": "norte", "rs": "sul"}
MODELOS = ["2009", "2010", "2015", "2020", None]


# ----------------------------------------------------------------------
# Banco sintético
# ----------------------------------------------------------------------
def _dados_sinteticos(seed: int = 7) -> dict[str, pd.DataFrame]:
    rng = np.random.default_rng(seed)
    secoes, votos, totais, issues = [], [], [], []
    issue_id = 1
    for uf, regiao in UFS.items():
        for mun in range(3):
            for zona in range(2):
                for sec in range(14):
                    base = dict(
                        uf=uf, regiao=regiao, municipio=f"{uf.upper()}-MUN{mun}",
                        zona=f"{zona + 1:04d}", secao=f"{sec + 1:04d}",
                    )
                    for turno in (1, 2):
                        if turno == 2 and rng.random() < 0.08:
                            continue  # seção ausente no 2º turno
                        sid = f"{turno}T/{uf}/{mun}/{base['zona']}/{base['secao']}"
                        aptos = int(rng.integers(50, 450))
                        comp = int(aptos * rng.uniform(0.6, 0.95))
                        reserva = rng.random() < 0.1
                        has_issues = rng.random() < 0.3
                        bio = None if rng.random() < 0.05 else float(
                            0.0 if rng.random() < 0.05 else rng.uniform(60, 100))
                        dur = None if rng.random() < 0.05 else int(rng.normal(540, 40))
                        if dur is not None and rng.random() < 0.02:
                            dur = int(rng.integers(30, 200))  # outlier de duração
                        secoes.append(dict(
                            id=sid, turno=turno, **base,
                            modelo_urna=MODELOS[int(rng.integers(0, len(MODELOS)))],
                            tipo_urna="reservaSecao" if reserva else "secao",
                            versao_sw="8.26.0.0", fuso_offset=0, emissao=None,
                            eleitores_aptos=aptos, comparecimento=comp, lib_codigo=0,
                            comp_biometrico=0, pct_biometria=bio,
                            pct_abstencao=float(100 - comp * 100 / aptos),
                            hora_abertura=None, hora_encerramento=None, duracao_min=dur,
                            reboots=int(rng.choice([0, 0, 0, 0, 1, 2])),
                            erros_log=int(rng.integers(0, 3)), alertas_mesario=0, votos_log=comp,
                            substituicoes=int(rng.choice([0, 0, 0, 1])),
                            is_reserva=bool(reserva), has_issues=bool(has_issues),
                            n_issues=0,
                        ))
                        # Presidente: candidatos variam por turno; quantidades com
                        # várias ordens de grandeza (Benford) e alguns zeros
                        # 13 e 22 dividem um total com fração perto de 50%, com
                        # algumas seções extremas (outliers de % Lula)
                        cands = [13, 22, 12, 15, 44] if turno == 1 else [13, 22]
                        sem_nominal = rng.random() < 0.02
                        total_1322 = int(rng.lognormal(4.0, 1.0))
                        frac = 0.99 if rng.random() < 0.02 else float(np.clip(rng.normal(0.5, 0.05), 0, 1))
                        q_por_cand = {13: round(total_1322 * frac)}
                        q_por_cand[22] = total_1322 - q_por_cand[13]
                        for c in cands:
                            if sem_nominal or (c == 22 and rng.random() < 0.05):
                                continue
                            q = q_por_cand.get(c, int(rng.lognormal(1.5, 1.2)))
                            votos.append((sid, 1, "Presidente", 1, "nominal", c, c, q))
                        for tipo in ("branco", "nulo"):
                            if rng.random() < 0.7:
                                votos.append((sid, 1, "Presidente", 1, tipo, None, None,
                                               int(rng.integers(0, 40))))
                        if turno == 1:
                            for c in rng.choice(np.arange(1000, 1060), size=12, replace=False):
                                votos.append((sid, 2, "Deputado Federal", 6, "nominal", int(c),
                                              int(c) // 100, int(rng.lognormal(1.5, 1.3))))
                            votos.append((sid, 2, "Deputado Federal", 6, "legenda", None, 10,
                                          int(rng.integers(0, 20))))
                            for c in (10, 11, 15):
                                votos.append((sid, 3, "Governador", 3, "nominal", c, c,
                                              int(rng.lognormal(3.0, 1.0))))
                        for cargo in (["Presidente", "Governador", "Deputado Federal"]
                                      if turno == 1 else ["Presidente"]):
                            nulos = int(rng.integers(0, 30))
                            brancos = int(rng.integers(0, 30))
                            if rng.random() < 0.01:
                                nulos = int(rng.integers(120, 200))  # outlier de nulos
                            nominais = int(rng.integers(0, 300))
                            total = 0 if rng.random() < 0.01 else nominais + nulos + brancos
                            totais.append((sid, 1, cargo, 1, comp, nominais, brancos, nulos, 0, total))
                        if has_issues:
                            for _ in range(int(rng.integers(1, 4))):
                                cod, sev = [("C01", "critica"), ("C05", "critica"), ("A03", "alta"),
                                            ("A02", "alta"), ("M03", "media"),
                                            ("I05", "informativa")][int(rng.integers(0, 6))]
                                issues.append((issue_id, sid, cod, sev, "desc", "base", "det"))
                                issue_id += 1
    cols_v = ["secao_id", "eleicao_id", "cargo", "codigo_cargo", "tipo_voto",
              "codigo_candidato", "partido", "quantidade"]
    cols_t = ["secao_id", "eleicao_id", "cargo", "codigo_cargo", "comparecimento", "nominais",
              "brancos", "nulos", "legenda", "total"]
    cols_i = ["id", "secao_id", "codigo", "severidade", "descricao", "base_legal", "detalhes"]
    return {
        "secoes": pd.DataFrame(secoes),
        "votos": pd.DataFrame(votos, columns=cols_v),
        "totais_cargo": pd.DataFrame(totais, columns=cols_t),
        "issues": pd.DataFrame(issues, columns=cols_i),
    }


def _montar_banco(path: Path, dados: dict, com_agregados: bool,
                  hashes_verificados: bool | None = None) -> None:
    """Monta o banco; ``hashes_verificados`` None = sem tabela metadados (base antiga)."""
    conn = duckdb.connect(str(path))
    for stmt in SCHEMA.read_text(encoding="utf-8").split(";;"):
        if stmt.strip():
            conn.execute(stmt)
    for table in ("secoes", "issues", "totais_cargo", "votos"):
        conn.register("df_tmp", dados[table])
        cols = ", ".join(dados[table].columns)
        conn.execute(f"INSERT INTO {table} ({cols}) SELECT {cols} FROM df_tmp")
        conn.unregister("df_tmp")
    if com_agregados:
        aggregates.create_aggregates(conn)
    if hashes_verificados is not None:
        metadados.gravar_verificacao_hashes(conn, hashes_verificados, origem="teste")
    conn.close()


class Store:
    """Store mínimo (mesma interface usada pelas análises)."""

    def __init__(self, path: Path):
        self.conn = duckdb.connect(str(path), read_only=True)

    def query_df(self, sql, params=None):
        return self.conn.execute(sql, list(params or [])).fetchdf()

    def query(self, sql, params=None):
        return self.query_df(sql, params).to_dict(orient="records")


@pytest.fixture(scope="module")
def stores(tmp_path_factory):
    pasta = tmp_path_factory.mktemp("agg")
    dados = _dados_sinteticos()
    _montar_banco(pasta / "agg.duckdb", dados, com_agregados=True)
    _montar_banco(pasta / "bruto.duckdb", dados, com_agregados=False)
    com, sem = Store(pasta / "agg.duckdb"), Store(pasta / "bruto.duckdb")
    yield com, sem
    com.conn.close()
    sem.conn.close()


FILTROS = {
    "sem_filtro": Filters.build(),
    "turno1": Filters.build(turno=1),
    "turno2": Filters.build(turno=2),
    "ufs": Filters.build(ufs=["sp", "ba"]),
    "regiao": Filters.build(regioes=["sudeste"]),
    "municipio": Filters.build(ufs=["sp"], municipios=["SP-MUN0", "SP-MUN2"]),  # fora dos cubos
    "modelo_reserva": Filters.build(turno=1, modelos=["2020", "2015"], tipo_urna="Normal"),
    "reserva": Filters.build(tipo_urna="Reserva"),
    "issues": Filters.build(turno=1, ufs=["mg"], apenas_issues=True),
}


# ----------------------------------------------------------------------
# Comparação
# ----------------------------------------------------------------------
def _canon(df: pd.DataFrame) -> pd.DataFrame:
    """Ordem canônica (a ordem de empates não é garantida em nenhuma versão)."""
    if df.empty:
        return df.reset_index(drop=True)
    tmp = df.copy()
    for col in tmp.columns:
        if isinstance(tmp[col].dtype, pd.CategoricalDtype):
            tmp[col] = tmp[col].astype(str)
    order = tmp.astype(str).sort_values(list(tmp.columns)).index
    return df.loc[order].reset_index(drop=True)


def _assert_equal(novo_res, antigo_res, ctx=""):
    if isinstance(antigo_res, pd.DataFrame):
        assert isinstance(novo_res, pd.DataFrame), ctx
        assert list(novo_res.columns) == list(antigo_res.columns), ctx
        assert len(novo_res) == len(antigo_res), ctx
        pd.testing.assert_frame_equal(
            _canon(novo_res), _canon(antigo_res), check_dtype=True,
            check_exact=False, rtol=1e-9, atol=1e-12, obj=ctx,
        )
    elif isinstance(antigo_res, dict):
        assert novo_res.keys() == antigo_res.keys(), ctx
        for k in antigo_res:
            _assert_equal(novo_res[k], antigo_res[k], f"{ctx}[{k}]")
    elif isinstance(antigo_res, list):
        assert len(novo_res) == len(antigo_res), ctx
        for i, (a, b) in enumerate(zip(novo_res, antigo_res, strict=True)):
            _assert_equal(a, b, f"{ctx}[{i}]")
    elif isinstance(antigo_res, float) and not isinstance(antigo_res, bool):
        if math.isnan(antigo_res):
            assert math.isnan(novo_res), ctx
        else:
            assert novo_res == pytest.approx(antigo_res, rel=1e-9, abs=1e-12), ctx
    else:
        assert novo_res == antigo_res, ctx


FUNCOES = [
    "benford_first_digit", "benford_chi_squared", "benford_by_state", "benford_second_digit",
    "benford_second_digit_chi", "benford_all_offices", "zscore_outliers", "outlier_summary",
    "reboot_vote_distribution", "reboot_by_state", "reboot_candidate_correlation",
    "biometry_vs_vote",
    "abnormal_duration_sections", "duration_vs_vote", "model_vote_pattern",
    "null_blank_by_section", "null_blank_summary", "null_blank_vs_result",
    "candidate_section_distribution", "candidate_extreme_sections",
    "candidate_distribution_by_state", "reserve_vote_pattern",
    "substitution_vs_result", "zscore_outliers_by_state",
]
# Not in the list above: the old versions of cross_turno_vote_migration,
# geographic_issue_vs_result and map_state_votes divided by the votes of 13 and 22
# only. See test_percentuais_usam_os_votos_validos.


# These now compare a section only with the ones of its own round
LINHAS_POR_TURNO = {"zscore_outliers", "zscore_outliers_by_state", "null_blank_by_section",
                    "candidate_section_distribution"}
RESUMOS_POR_TURNO = {"outlier_summary", "null_blank_summary"}


def test_agregados_criados_e_nao_vazios(stores):
    com, sem = stores
    assert aggregates.available_tables(com) == frozenset(aggregates.AGGREGATE_TABLES)
    assert aggregates.available_tables(sem) == frozenset()
    for nome in aggregates.AGGREGATE_TABLES:
        assert com.query_df(f"SELECT COUNT(*) AS n FROM {nome}")["n"][0] > 0


def test_cubo_usado_so_quando_filtro_permite(stores):
    com, sem = stores
    assert aggregates.cube_source(com, FILTROS["ufs"]["where"], "agg_benford_cargo").is_cube
    assert not aggregates.cube_source(com, FILTROS["municipio"]["where"], "agg_benford_cargo").is_cube
    assert not aggregates.cube_source(sem, FILTROS["ufs"]["where"], "agg_benford_cargo").is_cube
    assert aggregates.cube_usable("1=1")
    assert not aggregates.cube_usable("s.zona = ?")


@pytest.mark.parametrize("filtro", list(FILTROS))
@pytest.mark.parametrize("nome", FUNCOES)
def test_funcao_equivale_a_versao_antiga(stores, nome, filtro):
    com, sem = stores
    f = FILTROS[filtro]
    if f.turno is None and nome in RESUMOS_POR_TURNO:
        pytest.skip("counts the rows of the functions above, checked there")
    if f.turno is None and nome in LINHAS_POR_TURNO:
        esperado = pd.concat([getattr(legacy, nome)(sem, f.with_turno(t)) for t in (1, 2)], ignore_index=True)
    else:
        esperado = getattr(legacy, nome)(sem, f)
    assert not (isinstance(esperado, pd.DataFrame) and esperado.empty and filtro == "sem_filtro"), \
        f"{nome}: dados sintéticos não exercitam a função"
    for store, origem in ((com, "agregados"), (sem, "fonte bruta")):
        obtido = getattr(novo, nome)(store, f)
        if nome == "reboot_candidate_correlation":  # same test, sentence now with pt-BR numbers
            esperado["conclusion"] = obtido["conclusion"]
        _assert_equal(obtido, esperado, f"{nome}/{filtro}/{origem}")


# Consultas que antes ficavam nas páginas (SQL original copiado de lá)
def _legado_votos_amostra(store, f):  # veredicto.py
    return store.query_df(f"""
        SELECT v.codigo_candidato as candidato, SUM(v.quantidade) as votos
        FROM votos v JOIN secoes s ON v.secao_id = s.id
        WHERE {f['where']} AND v.cargo = 'Presidente' AND v.tipo_voto = 'nominal'
        GROUP BY v.codigo_candidato ORDER BY votos DESC
    """, f["params"])


def _legado_dist_issues(store, f):  # veredicto.py
    return store.query_df(f"""
        SELECT
            CASE WHEN s.has_issues THEN 'Com Issues' ELSE 'Sem Issues' END as grupo,
            v.codigo_candidato as candidato,
            SUM(v.quantidade) as votos
        FROM votos v JOIN secoes s ON v.secao_id = s.id
        WHERE {f['where']} AND v.cargo = 'Presidente' AND v.tipo_voto = 'nominal'
            AND v.codigo_candidato IN (13, 22)
        GROUP BY grupo, v.codigo_candidato
        ORDER BY grupo, votos DESC
    """, f["params"])


def _legado_modelo_voto(store, f):  # veredicto.py
    return store.query_df(f"""
        SELECT
            'UE' || s.modelo_urna as modelo,
            COUNT(DISTINCT s.id) as secoes,
            SUM(CASE WHEN v.codigo_candidato = 13 THEN v.quantidade ELSE 0 END) as lula,
            SUM(CASE WHEN v.codigo_candidato = 22 THEN v.quantidade ELSE 0 END) as bolsonaro,
            SUM(v.quantidade) as total
        FROM votos v JOIN secoes s ON v.secao_id = s.id
        WHERE {f['where']} AND v.cargo = 'Presidente' AND v.tipo_voto = 'nominal'
            AND v.codigo_candidato IN (13, 22) AND s.modelo_urna IS NOT NULL
        GROUP BY s.modelo_urna ORDER BY s.modelo_urna
    """, f["params"])


def _votacao_linha_a_linha(store, f, cargo):  # votacao.py (sem LIMIT: empates no corte)
    """Votes per candidacy and round, from the raw table: the number is only unique inside the state."""
    disputa = ["turno"] if cargo == "Presidente" else ["turno", "uf"]
    chaves = ", ".join(f"s.{c}" for c in disputa)
    df = store.query_df(f"""
        SELECT
            {chaves},
            v.codigo_candidato as candidato,
            v.partido,
            SUM(v.quantidade) as votos,
            COUNT(DISTINCT v.secao_id) as secoes
        FROM votos v JOIN secoes s ON v.secao_id = s.id
        WHERE {f['where']}
            AND v.cargo = ?
            AND v.tipo_voto = 'nominal'
            AND v.codigo_candidato IS NOT NULL
        GROUP BY {chaves}, v.codigo_candidato, v.partido
        ORDER BY votos DESC
    """, list(f["params"]) + [cargo])
    total = df.groupby(disputa)["votos"].transform("sum")
    return df.assign(pct=(df["votos"] / total * 100).astype("float64"))


def _legado_hist(store, f):  # votacao.py
    return store.query_df(f"""
        SELECT
            s.id AS secao_id,
            s.uf,
            SUM(CASE WHEN v.codigo_candidato = 13 THEN v.quantidade ELSE 0 END) AS votos_13,
            SUM(CASE WHEN v.codigo_candidato = 22 THEN v.quantidade ELSE 0 END) AS votos_22
        FROM votos v
        JOIN secoes s ON v.secao_id = s.id
        WHERE {f['where']}
            AND v.cargo = 'Presidente'
            AND v.tipo_voto = 'nominal'
            AND v.codigo_candidato IN (13, 22)
        GROUP BY s.id, s.uf
        HAVING (SUM(CASE WHEN v.codigo_candidato = 13 THEN v.quantidade ELSE 0 END)
              + SUM(CASE WHEN v.codigo_candidato = 22 THEN v.quantidade ELSE 0 END)) > 0
    """, f["params"])


def _legado_votos_turno(store, f):  # turnos.py
    base_where, base_params = f.where_sql(include_turno=False)
    df = store.query_df(f"""
        SELECT
            s.turno,
            v.codigo_candidato as candidato,
            SUM(v.quantidade) as votos
        FROM votos v JOIN secoes s ON v.secao_id = s.id
        WHERE {base_where}
            AND v.cargo = 'Presidente' AND v.tipo_voto = 'nominal'
        GROUP BY s.turno, v.codigo_candidato
        ORDER BY s.turno, votos DESC
    """, base_params)
    df["votos_validos"] = df.groupby("turno")["votos"].transform("sum")
    return df[df["candidato"].isin([13, 22])].reset_index(drop=True)


def _legado_votos_pres_turno(store, f):  # compute_confidence_score
    return store.query_df(f"""
        SELECT
            s.turno,
            v.codigo_candidato AS candidato,
            SUM(v.quantidade) AS votos
        FROM votos v JOIN secoes s ON v.secao_id = s.id
        WHERE {f['where']}
            AND v.cargo = 'Presidente'
            AND v.tipo_voto = 'nominal'
        GROUP BY s.turno, v.codigo_candidato
        ORDER BY s.turno, votos DESC
    """, f["params"])


@pytest.mark.parametrize("filtro", list(FILTROS))
def test_consultas_das_paginas_equivalem(stores, filtro):
    com, sem = stores
    f = FILTROS[filtro]
    casos = [
        (novo.presidente_votos_por_candidato, (), _legado_votos_amostra),
        (novo.votos_13_22_por_grupo,
         ("CASE WHEN s.has_issues THEN 'Com Issues' ELSE 'Sem Issues' END",), _legado_dist_issues),
        (novo.presidente_13_22_por_modelo, (), _legado_modelo_voto),
        (novo.presidente_13_22_por_secao, (), _legado_hist),
        (novo.presidente_13_22_por_turno, (), _legado_votos_turno),
    ]
    for store in (com, sem):
        for fn, args, legado in casos:
            _assert_equal(fn(store, f, *args), legado(sem, f), f"{fn.__name__}/{filtro}")
        for cargo in ("Presidente", "Governador", "Deputado Federal"):
            esperado = _votacao_linha_a_linha(sem, f, cargo)
            obtido = novo.votos_por_candidato(store, f, cargo, limite=10_000)
            _assert_equal(obtido, esperado, f"votacao/{cargo}/{filtro}")
            if len(esperado) > 20:  # o LIMIT 20 corta só depois da maior votação
                top = novo.votos_por_candidato(store, f, cargo)
                assert len(top) == 20
                assert top["votos"].tolist() == esperado["votos"].head(20).tolist()

        # Parte de votos do score de confiança (por turno e candidato)
        src = aggregates.cube_source(store, f["where"], "agg_votos_nominais")
        obtido = store.query_df(f"""
            SELECT s.turno, s.codigo_candidato AS candidato, SUM(s.votos) AS votos
            FROM {src.sql} s WHERE {f['where']} AND s.cargo = 'Presidente'
            GROUP BY s.turno, s.codigo_candidato ORDER BY s.turno, votos DESC
        """, f["params"])
        _assert_equal(obtido, _legado_votos_pres_turno(sem, f), f"votos_pres/{filtro}")


@pytest.mark.parametrize("filtro", ["sem_filtro", "turno1", "municipio"])
def test_percentuais_usam_os_votos_validos(stores, filtro):
    """Shares of 13 and 22 are over all the nominal votes for President, not over the two of them."""
    com, sem = stores
    f = FILTROS[filtro]
    votos = sem.query_df(f"""
        SELECT s.uf, s.turno, v.codigo_candidato AS candidato, SUM(v.quantidade) AS votos
        FROM votos v JOIN secoes s ON v.secao_id = s.id
        WHERE {f.where_sql(include_turno=False)[0]} AND v.cargo = 'Presidente' AND v.tipo_voto = 'nominal'
        GROUP BY ALL
    """, f.where_sql(include_turno=False)[1])

    def pct(sel, candidato):
        return round(sel.loc[sel["candidato"] == candidato, "votos"].sum() / sel["votos"].sum() * 100, 2)

    for store in (com, sem):
        migracao = novo.cross_turno_vote_migration(store, f).set_index("uf")
        mapa = novo.map_state_votes(store, f).set_index("uf")
        geo = novo.geographic_issue_vs_result(store, f).set_index("uf")
        for uf, da_uf in votos.groupby("uf"):
            t1, t2 = da_uf[da_uf["turno"] == 1], da_uf[da_uf["turno"] == 2]
            linha = migracao.loc[uf]
            assert linha["lula_t1_pct"] == pytest.approx(pct(t1, 13), abs=0.011)
            assert linha["bolso_t1_pct"] == pytest.approx(pct(t1, 22), abs=0.011)
            assert linha["lula_t2_pct"] == pytest.approx(pct(t2, 13), abs=0.011)
            assert linha["swing_lula"] == pytest.approx(pct(t2, 13) - pct(t1, 13), abs=0.021)
            filtrados = da_uf if f.turno is None else da_uf[da_uf["turno"] == f.turno]
            for tabela in (mapa, geo):
                assert tabela.loc[uf, "pct_lula"] == pytest.approx(pct(filtrados, 13), abs=0.011)
                assert tabela.loc[uf, "pct_bolso"] == pytest.approx(pct(filtrados, 22), abs=0.011)


def test_score_ignora_os_filtros_de_inconsistencia(stores):
    """Hiding an issue code in the sidebar must not turn it into "no occurrence found"."""
    com, _ = stores
    sem_filtro = novo.compute_confidence_score(com, Filters.build())
    assert {"CRITICO"} == {c["status"] for c in sem_filtro["categorias"] if "(C0" in c["nome"]}
    for filtro in ({"severidades": ["informativa"]}, {"codigos": ["M03"]}, {"grupos": ["operacional"]}):
        _assert_equal(novo.compute_confidence_score(com, Filters.build(**filtro)), sem_filtro, str(filtro))


def test_reinicio_sem_log_lido_fica_nao_verificado(stores, monkeypatch):
    """No log read: neither "no restart" nor a score for it."""
    com, _ = stores
    monkeypatch.setattr(novo, "_LOG_LIDO", "FALSE")
    f = Filters.build(turno=1)
    sem_reinicio = f.__class__(turno=1, conditions=(("s.reboots = 0", ()),))
    cat = next(c for c in novo.compute_confidence_score(com, sem_reinicio)["categorias"] if "reboots" in c["nome"])
    assert (cat["score"], cat["status"]) == (None, "NAO_VERIFICADO")
    cat = next(c for c in novo.compute_confidence_score(com, f)["categorias"] if "reboots" in c["nome"])
    assert cat["score"] is not None


def test_veredicto_de_recorte_nao_fala_do_resultado(stores):
    com, _ = stores
    f = Filters.build(turno=1, ufs=["sp"], tipo_urna="Reserva")
    texto = novo.compute_confidence_score(com, f)["veredicto_auditoria"]
    assert "só para as seções filtradas" in texto and "NÃO encontrou" not in texto
    relatorio = novo.generate_text_report(com, f)
    assert "Filtros: Turno: 1; UF: SP; Só urnas de reserva" in relatorio
    assert "não provam fraude nem lisura" in relatorio


def test_relatorio_excel_abre_com_todas_as_planilhas(stores):
    com, _ = stores
    planilhas = pd.read_excel(novo.generate_excel_report(com, FILTROS["turno1"]), sheet_name=None)
    assert list(planilhas) == ["Resumo", "Por Estado", "Issues", "Outliers", "Reboots"]
    resumo = planilhas["Resumo"].set_index("Métrica")["Valor"]
    esperado = com.query_df("SELECT SUM(votos_log) AS n, COUNT(*) AS secoes FROM secoes WHERE turno = 1").iloc[0]
    assert int(resumo["Votos registrados no log"]) == esperado["n"]
    assert int(resumo["Total de Seções"]) == esperado["secoes"]
    assert not planilhas["Issues"].empty and not planilhas["Reboots"].empty


@pytest.mark.parametrize("filtro", ["sem_filtro", "turno1", "municipio", "issues"])
def test_score_de_confianca_igual_com_e_sem_agregados(stores, filtro):
    com, sem = stores
    f = FILTROS[filtro]
    _assert_equal(novo.compute_confidence_score(com, f), novo.compute_confidence_score(sem, f), filtro)


def test_filtro_legado_em_dict_usa_fonte_bruta(stores):
    com, sem = stores
    f = {"where": "s.uf IN (?) AND s.zona = ?", "params": ["sp", "0001"],
         "issue_where": "1=1", "issue_params": [], "turno": None}
    _assert_equal(novo.benford_all_offices(com, f), legacy.benford_all_offices(sem, f), "dict")
    _assert_equal(novo.benford_first_digit(com, f), legacy.benford_first_digit(sem, f), "dict")


# ----------------------------------------------------------------------
# Integridade de hash: base verificada x não verificada
# ----------------------------------------------------------------------
# A base sintética padrão tem issues C01, logo é inferida como verificada
# (só a verificação SHA-512 gera C01) e os testes acima cobrem o caminho
# "verificado". As bases abaixo não têm C01/E01, como a base real de 2022.
def _sem_c01(dados: dict) -> dict:
    dados = dict(dados)
    iss = dados["issues"]
    dados["issues"] = iss[~iss["codigo"].isin(["C01", "E01"])].reset_index(drop=True)
    return dados


@pytest.fixture(scope="module")
def bases_hash(tmp_path_factory):
    """Bancos sem C01: sem metadados (com/sem agregados), flag false e flag true."""
    pasta = tmp_path_factory.mktemp("hash")
    dados = _sem_c01(_dados_sinteticos())
    specs = {
        "ausente_agg": (True, None),
        "ausente_bruto": (False, None),
        "false_agg": (True, False),
        "true_agg": (True, True),
    }
    lojas = {}
    for nome, (agg, flag) in specs.items():
        _montar_banco(pasta / f"{nome}.duckdb", dados, com_agregados=agg, hashes_verificados=flag)
        lojas[nome] = Store(pasta / f"{nome}.duckdb")
    # Base com C01 mas flag false: o metadado é autoritativo para o status
    _montar_banco(pasta / "c01_false.duckdb", _dados_sinteticos(), com_agregados=True,
                  hashes_verificados=False)
    lojas["c01_false"] = Store(pasta / "c01_false.duckdb")
    yield lojas
    for loja in lojas.values():
        loja.conn.close()


def _cat_hash(res: dict) -> dict:
    return next(c for c in res["categorias"] if c["nome"].startswith("Integridade hash"))


def _media_ponderada(categorias: list[dict]) -> float:
    avaliadas = [c for c in categorias if c["score"] is not None]
    return sum(c["score"] * c["peso"] for c in avaliadas) / sum(c["peso"] for c in avaliadas)


def test_status_de_verificacao_de_hash(stores, bases_hash):
    com, _ = stores
    assert novo.hash_verification_status(com) == {"verificado": True, "fonte": "issues"}
    assert novo.hash_verification_status(bases_hash["ausente_agg"]) == {
        "verificado": False, "fonte": "ausente"}
    assert novo.hash_verification_status(bases_hash["false_agg"]) == {
        "verificado": False, "fonte": "metadados"}
    assert novo.hash_verification_status(bases_hash["true_agg"]) == {
        "verificado": True, "fonte": "metadados"}
    assert novo.hash_verification_status(bases_hash["c01_false"]) == {
        "verificado": False, "fonte": "metadados"}


def test_e01_sozinho_nao_indica_verificacao_de_hash(tmp_path):
    """An unreadable log also yields E01, with the hash check turned off."""
    dados = _sem_c01(_dados_sinteticos())
    dados["issues"].loc[0, "codigo"] = "E01"
    _montar_banco(tmp_path / "e01.duckdb", dados, com_agregados=False, hashes_verificados=None)
    loja = Store(tmp_path / "e01.duckdb")
    try:
        assert novo.hash_verification_status(loja) == {"verificado": False, "fonte": "ausente"}
    finally:
        loja.conn.close()


@pytest.mark.parametrize("base", ["ausente_agg", "false_agg"])
@pytest.mark.parametrize("filtro", ["sem_filtro", "turno1", "municipio"])
def test_score_nao_verificado_exclui_hash_e_renormaliza(bases_hash, base, filtro):
    f = FILTROS[filtro]
    res = novo.compute_confidence_score(bases_hash[base], f)
    cat = _cat_hash(res)
    assert cat["score"] is None
    assert cat["status"] == "NAO_VERIFICADO"
    assert cat["peso"] == 25
    assert "Não verificado" in cat["detalhe"]
    assert res["hashes_verificados"] is False
    assert res["nota_integridade"] == novo.NOTA_HASH_NAO_VERIFICADO
    assert "renormalizados" in res["justificativa"]

    # Renormalização: média dos 5 componentes restantes (pesos somam 60)
    outras = [c for c in res["categorias"] if c is not cat]
    assert sum(c["peso"] for c in outras) == 60
    esperado = sum(c["score"] * c["peso"] for c in outras if c["score"] is not None) / 60
    assert res["score"] == pytest.approx(round(esperado, 1), abs=1e-9)
    assert 0.0 <= res["score"] <= 100.0

    # Os demais componentes não mudam com a verificação
    verif = novo.compute_confidence_score(bases_hash["true_agg"], f)
    assert [c for c in verif["categorias"] if c["nome"] != cat["nome"]] == outras


@pytest.mark.parametrize("filtro", ["sem_filtro", "turno1", "municipio"])
def test_score_verificado_mantem_formula_original(bases_hash, filtro):
    f = FILTROS[filtro]
    res = novo.compute_confidence_score(bases_hash["true_agg"], f)
    cat = _cat_hash(res)
    assert cat == {"nome": "Integridade hash (C01)", "score": 100.0, "peso": 25,
                   "status": "OK", "detalhe": "Nenhum hash SHA-512 inválido detectado."}
    assert res["hashes_verificados"] is True
    assert res["nota_integridade"] is None
    # Média ponderada dos 6 componentes com pesos somando 85 (Benford não entra)
    assert sum(c["peso"] for c in res["categorias"]) == 85
    assert res["score"] == pytest.approx(round(_media_ponderada(res["categorias"]), 1), abs=1e-9)


def test_benford_e_informativo_e_nao_entra_na_nota(bases_hash):
    """The project's own docs say votes per section do not follow Benford (docs/metodologia.md)."""
    res = novo.compute_confidence_score(bases_hash["true_agg"], FILTROS["sem_filtro"])
    benford = next(c for c in res["categorias"] if "Benford" in c["nome"])
    assert (benford["score"], benford["peso"], benford["status"]) == (None, 0, "INFORMATIVO")
    assert "Cramér's V" in benford["detalhe"] and "Investigação recomendada" not in benford["detalhe"]
    assert not [v for v in res["vulnerabilidades"] if "Benford" in v]
    assert "baseado em 6 categorias" in res["justificativa"]
    texto = novo.generate_text_report(bases_hash["true_agg"], FILTROS["sem_filtro"])
    assert "Lei de Benford: fora da nota" in texto


def test_score_conta_cada_secao_atipica_uma_vez_e_usa_numeros_pt_br(stores):
    com, _ = stores
    f = FILTROS["sem_filtro"]
    atipicas = novo.zscore_outliers(com, f)
    assert atipicas["id"].nunique() < len(atipicas)  # some section is atypical in two metrics
    res = novo.compute_confidence_score(com, f)
    detalhe = next(c["detalhe"] for c in res["categorias"] if "outliers" in c["nome"])
    assert detalhe.startswith(f"{atipicas['id'].nunique()} seções com valor atípico")
    textos = " ".join([res["justificativa"], res["veredicto_votos"], *res["vulnerabilidades"],
                       *(c["detalhe"] for c in res["categorias"])])
    assert not re.search(r"\d\.\d{1,2}(%| p\.p\.)", textos), textos
    votos = int(com.query_df("SELECT SUM(comparecimento) AS n FROM secoes")["n"][0])
    assert f"({votos:,} votos".replace(",", ".") in res["justificativa"]


def test_diferenca_sem_as_secoes_com_ocorrencia(stores):
    com, sem = stores
    f = FILTROS["turno1"]
    codigos = ("C01", "C05", "A02", "A03", "M03")
    marcadas = set(sem.query_df(
        f"SELECT DISTINCT secao_id FROM issues WHERE codigo IN {codigos}")["secao_id"])
    v = sem.query_df("SELECT secao_id, codigo_candidato c, quantidade q FROM votos "
                     "WHERE cargo = 'Presidente' AND tipo_voto = 'nominal' AND secao_id LIKE '1T/%'")
    v["saldo"] = v["q"] * v["c"].map({13: 1, 22: -1}).fillna(0)
    s = sem.query_df("SELECT id, comparecimento FROM secoes WHERE turno = 1")
    s = s[s["id"].isin(marcadas)]
    esperado = {"secoes": len(s), "comparecimento": s["comparecimento"].sum(), "diferenca": v["saldo"].sum(),
                "diferenca_sem": v.loc[~v["secao_id"].isin(marcadas), "saldo"].sum()}
    assert 0 < esperado["secoes"] and esperado["diferenca"] != esperado["diferenca_sem"]
    for store in (com, sem):
        assert novo.diferenca_sem_secoes_com(store, f, codigos) == esperado


def test_c01_existente_pontua_mesmo_com_flag_false(bases_hash):
    res = novo.compute_confidence_score(bases_hash["c01_false"], FILTROS["sem_filtro"])
    cat = _cat_hash(res)
    assert cat["status"] == "CRITICO"
    assert isinstance(cat["score"], float)
    assert any("C01" in v for v in res["vulnerabilidades"])


@pytest.mark.parametrize("filtro", ["sem_filtro", "turno1", "municipio", "issues"])
def test_score_nao_verificado_igual_com_e_sem_agregados(bases_hash, filtro):
    f = FILTROS[filtro]
    _assert_equal(novo.compute_confidence_score(bases_hash["ausente_agg"], f),
                  novo.compute_confidence_score(bases_hash["ausente_bruto"], f), filtro)


def test_relatorio_texto_mostra_hash_nao_verificado(bases_hash):
    texto = novo.generate_text_report(bases_hash["false_agg"], FILTROS["sem_filtro"])
    assert "Integridade hash (C01): Não verificado" in texto
    assert "Nota sobre integridade de hash" in texto
    assert "% de seções íntegras:  não verificado" in texto


def test_secao_sem_verificacao_de_hash_nao_conta_como_valida(bases_hash, tmp_path):
    f = FILTROS["sem_filtro"]
    total = int(bases_hash["true_agg"].query_df("SELECT COUNT(*) AS n FROM secoes")["n"][0])
    assert novo.signature_integrity_summary(bases_hash["true_agg"], f) == {
        "total_secoes": total, "secoes_hash_ok": total, "secoes_hash_falha": 0,
        "secoes_nao_verificadas": 0, "pct_ok": 100.0}
    for base in ("false_agg", "ausente_agg"):
        assert novo.signature_integrity_summary(bases_hash[base], f) == {
            "total_secoes": total, "secoes_hash_ok": 0, "secoes_hash_falha": 0,
            "secoes_nao_verificadas": total, "pct_ok": None}

    # C01 found in a base that was not fully checked: the failures count, the rest stays unknown
    com_c01 = novo.signature_integrity_summary(bases_hash["c01_false"], f)
    assert com_c01["secoes_hash_falha"] > 0 and com_c01["pct_ok"] is None
    assert com_c01["secoes_hash_falha"] + com_c01["secoes_nao_verificadas"] == total

    # E01 in a checked base: that section could not be verified
    dados = _sem_c01(_dados_sinteticos())
    dados["issues"].loc[0, "codigo"] = "E01"
    _montar_banco(tmp_path / "e01.duckdb", dados, com_agregados=False, hashes_verificados=True)
    loja = Store(tmp_path / "e01.duckdb")
    try:
        sig = novo.signature_integrity_summary(loja, f)
        assert (sig["secoes_hash_ok"], sig["secoes_nao_verificadas"]) == (total - 1, 1)
    finally:
        loja.conn.close()


# ----------------------------------------------------------------------
# Base com mais linhas do que as tabelas do painel exibem
# ----------------------------------------------------------------------
def dados_grandes(n: int = 20_000, extremas_13: int = 1200, extremas_22: int = 10) -> dict[str, pd.DataFrame]:
    """One state with 600 cities; the first sections are extreme (13, then 22, then ordinary)."""
    i = np.arange(n)
    sid = [f"1T/mg/{k:05d}" for k in i]
    dom_13, dom_22 = i < extremas_13, (i >= extremas_13) & (i < extremas_13 + extremas_22)
    v13 = np.where(dom_13, 100, np.where(dom_22, 0, 49 + i % 3))
    nulos = np.where(dom_13, 180, 10 + i % 3)
    secoes = pd.DataFrame({
        "id": sid, "turno": 1, "uf": "mg", "regiao": "sudeste",
        "municipio": [f"{10_000 + k % 600}" for k in i], "zona": [f"{k % 40 + 1:04d}" for k in i],
        "secao": [f"{k:04d}" for k in i], "modelo_urna": "2020", "tipo_urna": "secao", "versao_sw": "8.26.0.0",
        "fuso_offset": 0, "eleitores_aptos": 250, "comparecimento": 200, "lib_codigo": 0,
        "comp_biometrico": 200, "pct_biometria": np.where(i % 4 == 0, 100.0, 92.5), "pct_abstencao": 20.0,
        "duracao_min": 540, "reboots": 0, "erros_log": 0, "alertas_mesario": 0, "votos_log": 200,
        "substituicoes": 0, "is_reserva": False, "has_issues": dom_13, "n_issues": dom_13.astype(int),
    })
    votos = pd.concat([
        pd.DataFrame({"secao_id": sid, "eleicao_id": 1, "cargo": "Presidente", "codigo_cargo": 1,
                      "tipo_voto": "nominal", "codigo_candidato": c, "partido": c, "quantidade": q})
        for c, q in ((13, v13), (22, 100 - v13))
    ])
    totais = pd.DataFrame({"secao_id": sid, "eleicao_id": 1, "cargo": "Presidente", "codigo_cargo": 1,
                           "comparecimento": 200, "nominais": 100, "brancos": 10, "nulos": nulos,
                           "legenda": 0, "total": 110 + nulos})
    issues = pd.DataFrame({"id": i[:extremas_13], "secao_id": sid[:extremas_13], "codigo": "I03",
                           "severidade": "informativa", "descricao": "d", "base_legal": "b", "detalhes": "x"})
    return {"secoes": secoes, "votos": votos, "totais_cargo": totais, "issues": issues}


@pytest.fixture(scope="module")
def base_grande(tmp_path_factory):
    path = tmp_path_factory.mktemp("grande") / "grande.duckdb"
    _montar_banco(path, dados_grandes(), com_agregados=True, hashes_verificados=False)
    return path


def test_totais_de_outliers_contam_todas_as_secoes(base_grande):
    store, f = Store(base_grande), Filters.build()
    assert novo.candidate_extreme_sections(store, f)["tipo_extremo"].value_counts().to_dict() == {
        "dominancia_13": 1200, "dominancia_22": 10}
    assert len(novo.candidate_section_distribution(store, f)) == 1210
    assert len(novo.null_blank_by_section(store, f)) == 1200
    assert novo.null_blank_summary(store, f)["outliers_nulos"].sum() == 1200
    store.conn.close()


def test_histograma_de_biometria_inclui_cem_por_cento(base_grande):
    store = Store(base_grande)
    hist = novo.biometry_histogram_data(store, Filters.build()).set_index("faixa")
    assert hist["quantidade"].to_dict() == {"90-95%": 15_000, "95-100%": 5_000}
    assert hist["percentual"].sum() == pytest.approx(100)
    store.conn.close()
