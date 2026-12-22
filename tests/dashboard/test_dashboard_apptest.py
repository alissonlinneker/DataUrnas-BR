"""Smoke test do app com streamlit.testing (página inicial de 2026 e todas as páginas de 2022)."""

import os
import re
import sys
from pathlib import Path

import duckdb
import pytest

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "src"
sys.path.insert(0, str(SRC))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from test_aggregates_equivalencia import _dados_sinteticos, _montar_banco, dados_grandes  # noqa: E402

from dataurnas.dashboard.components.formatting import fmt_pct, fmt_pp  # noqa: E402

AppTest = pytest.importorskip("streamlit.testing.v1").AppTest

APP = SRC / "dataurnas" / "dashboard" / "app.py"


def test_app_inicial_2026_roda_sem_excecao():
    at = AppTest.from_file(str(APP), default_timeout=180)
    at.run()
    assert not at.exception, [e.value for e in at.exception]
    textos = " ".join(m.value for m in at.markdown)
    assert "Eleições 2026" in textos
    # nenhuma mensagem de erro amigável disparada por exceção interna
    assert not [w.value for w in at.warning if "Não foi possível" in w.value]

    # The home page carries the alert and the deadline, read from the verdict file
    from dataurnas.dashboard import data2026 as d26

    veredicto = d26.load_veredicto()
    aviso = next(e.value for e in at.error if veredicto["alerta"]["titulo"] in e.value)
    assert "Nenhum voto alterado foi encontrado." in aviso and len(aviso) < 300
    assert veredicto["prazo"] in [w.value for w in at.warning]
    assert "veredicto-2026" in [p.proto.page for p in at.get("page_link")]


# ----------------------------------------------------------------------
# 2022 pages on a small synthetic database (the real one is built from the
# Parquet files and is not available in CI)
# ----------------------------------------------------------------------
NAVEGACAO = (SRC / "dataurnas" / "dashboard" / "navigation.py").read_text(encoding="utf-8")
PAGINAS_2022 = re.findall(r"_page\((\w+)\.(\w+),", NAVEGACAO)
UF_SEM_REBOOT = "ac"


def test_lista_de_paginas_2022_vem_da_navegacao():
    assert len(PAGINAS_2022) >= 22


@pytest.fixture(scope="module")
def dados_2022():
    dados = _dados_sinteticos()
    secoes = dados["secoes"]
    secoes.loc[secoes["uf"] == UF_SEM_REBOOT, "reboots"] = 0
    secoes.loc[(secoes["uf"] == "rs") & (secoes["reboots"] == 0), "votos_log"] = 0  # log not read
    dados["totais_cargo"].loc[dados["totais_cargo"]["cargo"] == "Governador", "cargo"] = "Cargo 8"
    dados["votos"].loc[dados["votos"]["cargo"] == "Governador", "cargo"] = "Cargo 8"
    return dados


@pytest.fixture(scope="module")
def banco_2022(dados_2022, tmp_path_factory):
    path = tmp_path_factory.mktemp("db2022") / "eleicoes_2022.duckdb"
    _montar_banco(path, dados_2022, com_agregados=True, hashes_verificados=True)
    return path


def _abrir_2022(monkeypatch, banco, modulo: str, funcao: str, **filtros):
    monkeypatch.setenv("DATAURNAS_DB_PATH", str(banco))
    script = (
        "import sys\n"
        f"sys.path.insert(0, {str(SRC)!r})\n"
        "from dataurnas.dashboard.navigation import pagina_2022\n"
        f"from dataurnas.dashboard.paginas import {modulo}\n"
        f"pagina_2022({modulo}.{funcao}, 'teste')()\n"
    )
    at = AppTest.from_string(script, default_timeout=300)
    for chave, valor in filtros.items():
        at.session_state[f"flt_{chave}"] = valor
    at.run()
    assert not at.exception, [e.value for e in at.exception]
    avisos = [w.value for w in (*at.warning, *at.info, *at.error)]
    assert not [a for a in avisos if "Não foi possível" in a]
    return at


@pytest.mark.parametrize("turno", ["Ambos os Turnos", "2º Turno"])
@pytest.mark.parametrize(("modulo", "funcao"), PAGINAS_2022)
def test_paginas_2022_rodam_sem_excecao(monkeypatch, banco_2022, modulo, funcao, turno):
    at = _abrir_2022(monkeypatch, banco_2022, modulo, funcao, turno=turno)
    assert any("Eleições 2022" in m.value for m in at.markdown)
    assert not any("Banco de 2022 não encontrado" in m.value for m in at.markdown)


def test_reboots_em_recorte_sem_reinicio(monkeypatch, banco_2022):
    at = _abrir_2022(monkeypatch, banco_2022, "reboots", "tab_reboots_impact", ufs=[UF_SEM_REBOOT])
    assert any("Dados insuficientes" in i.value for i in at.info)


def test_secao_com_log_nao_lido_nao_conta_como_sem_reboot(monkeypatch, banco_2022):
    from dataurnas.dashboard.filters import Filters
    from dataurnas.dashboard.state import analysis, get_store

    monkeypatch.setenv("DATAURNAS_DB_PATH", str(banco_2022))
    store, f = get_store(), Filters.build(ufs=["rs"])
    assert set(analysis.reboot_vote_distribution(store, f)["grupo"]) == {"Com Reboot"}
    linha = analysis.reboot_by_state(store, f).iloc[0]
    assert linha["pct_lula_reboot"] > 0 and linha["pct_lula_normal"] != linha["pct_lula_normal"]  # NaN
    outra = analysis.reboot_vote_distribution(store, Filters.build(ufs=["sp"]))
    assert set(outra["grupo"]) == {"Com Reboot", "Sem Reboot"}


def test_votacao_mostra_deputado_distrital(monkeypatch, banco_2022):
    at = _abrir_2022(monkeypatch, banco_2022, "votacao", "tab_votacao")
    next(s for s in at.selectbox if s.label == "Cargo").select("Deputado Distrital").run()
    assert not at.exception
    assert not [i.value for i in at.info if "Nenhum voto nominal" in i.value]


def test_veredicto_filtrado_nao_compara_com_o_resultado_nacional(monkeypatch, banco_2022):
    at = _abrir_2022(monkeypatch, banco_2022, "veredicto", "tab_veredicto", turno="1º Turno", ufs=["ba"])
    textos = [x.value for x in (*at.success, *at.warning, *at.error, *at.markdown)]
    assert not [t for t in textos if "Desvio significativo" in t or "Desvio moderado" in t]
    assert any("retire os filtros" in i.value for i in at.info)


def test_veredicto_taxa_de_reboot_conta_secoes(monkeypatch, banco_2022, dados_2022):
    s = dados_2022["secoes"].query("turno == 1")
    s = s[(s["reboots"] > 0) | (s["votos_log"] > 0) | (s["comparecimento"] == 0)]   # log read
    pct = f"{(s['reboots'] > 0).mean() * 100:.1f}%".replace(".", ",")
    por_evento = f"{s['reboots'].sum() / len(s) * 100:.1f}%".replace(".", ",")
    assert pct != por_evento
    at = _abrir_2022(monkeypatch, banco_2022, "veredicto", "tab_veredicto", turno="1º Turno")
    linhas = [m.value for m in at.markdown if " reboots em " in m.value and "log lido" in m.value]
    assert linhas and all(f"({pct} das" in ln for ln in linhas)


def test_cache_das_analises_muda_com_o_banco(banco_2022, tmp_path):
    from dataurnas.dashboard.state import CachedAnalysis, DashboardStore

    copia = tmp_path / "db.duckdb"
    copia.write_bytes(banco_2022.read_bytes())
    antes = CachedAnalysis._versao(DashboardStore(str(copia)))
    copia.write_bytes(banco_2022.read_bytes() + b"x")
    assert CachedAnalysis._versao(DashboardStore(str(copia))) != antes


def test_banco_trocado_no_mesmo_caminho_e_lido_de_novo(monkeypatch, tmp_path):
    """download_and_build.py replaces the file while the panel holds the old one open."""
    from dataurnas.dashboard.state import get_store

    atual, novo = tmp_path / "atual.duckdb", tmp_path / "novo.duckdb"
    for path, valor in ((atual, 1), (novo, 2)):
        con = duckdb.connect(str(path))
        con.execute(f"CREATE TABLE secoes AS SELECT {valor} AS n")
        con.close()
    monkeypatch.setenv("DATAURNAS_DB_PATH", str(atual))
    antigo = get_store()  # a session still running keeps this one alive
    assert antigo.query_df("SELECT n FROM secoes")["n"].tolist() == [1]
    os.replace(novo, atual)
    assert get_store().query_df("SELECT n FROM secoes")["n"].tolist() == [2]


def test_painel_usa_as_tabelas_agregadas(monkeypatch, banco_2022):
    from dataurnas.dashboard import aggregates
    from dataurnas.dashboard.state import get_store

    monkeypatch.setenv("DATAURNAS_DB_PATH", str(banco_2022))
    assert aggregates.available_tables(get_store()) == frozenset(aggregates.AGGREGATE_TABLES)


# ----------------------------------------------------------------------
# What each 2022 page tells the reader
# ----------------------------------------------------------------------
@pytest.fixture(scope="module")
def banco_grande(tmp_path_factory):
    """20,000 sections, more than any table shows, compiled without the hash check."""
    path = tmp_path_factory.mktemp("dbgrande") / "eleicoes_2022.duckdb"
    _montar_banco(path, dados_grandes(), com_agregados=True, hashes_verificados=False)
    return path


def _metricas(at) -> dict[str, str]:
    return {m.label: m.value for m in at.metric}


def _tabela(at, *colunas):
    return next(d.value for d in at.dataframe if set(colunas) <= set(d.value.columns))


def test_turnos_compara_percentual_dos_votos_validos(monkeypatch, banco_2022, dados_2022):
    v = dados_2022["votos"].query("cargo == 'Presidente' and tipo_voto == 'nominal'")
    por_turno = v.assign(turno=v["secao_id"].str[0]).groupby(["turno", "codigo_candidato"])["quantidade"].sum()
    pct = {(t, c): por_turno[t, c] / por_turno[t].sum() * 100 for t in "12" for c in (13, 22)}
    at = _abrir_2022(monkeypatch, banco_2022, "turnos", "tab_comparacao_turnos")
    for rotulo, cand in (("Lula (PT)", 13), ("Bolsonaro (PL)", 22)):
        cartao = next(m for m in at.metric if m.label == rotulo)
        assert cartao.value == fmt_pct(pct["2", cand])
        assert cartao.delta == fmt_pp(pct["2", cand] - pct["1", cand])


def test_votacao_percentual_sobre_todos_os_votos_do_cargo(monkeypatch, banco_2022, dados_2022):
    v = dados_2022["votos"].query("cargo == 'Deputado Federal' and tipo_voto == 'nominal'")
    v = v.assign(uf=v["secao_id"].str.split("/").str[1])
    at = _abrir_2022(monkeypatch, banco_2022, "votacao", "tab_votacao")
    next(s for s in at.selectbox if s.label == "Cargo").select("Deputado Federal").run()
    tabela = _tabela(at, "uf", "candidato", "pct")
    assert len(tabela) == 20
    for linha in tabela.itertuples():
        da_uf = v[v["uf"] == linha.uf]
        votos = da_uf.loc[da_uf["codigo_candidato"] == linha.candidato, "quantidade"].sum()
        assert linha.votos == votos
        assert linha.pct == pytest.approx(votos / da_uf["quantidade"].sum() * 100)


def test_distribuicao_conta_as_secoes_extremas_antes_do_corte(monkeypatch, banco_grande):
    at = _abrir_2022(monkeypatch, banco_grande, "votacao", "tab_distribuicao_candidato")
    metricas = _metricas(at)
    assert metricas["Dominância 13 (95% ou mais)"] == "1.200"
    assert metricas["Dominância 22 (95% ou mais)"] == "10"
    assert metricas["Seções Outliers (z-score > 3)"] == "1.210"
    assert _tabela(at, "tipo_extremo")["tipo_extremo"].value_counts().to_dict() == {
        "13 com 95% ou mais": 500, "22 com 95% ou mais": 10}
    assert len(_tabela(at, "zscore", "votos_13")) == 500
    assert [c.value for c in at.caption if "Exibindo 510 de 1.210" in c.value]
    assert [c.value for c in at.caption if "Exibindo 500 de 1.210" in c.value]


def test_nulos_e_brancos_conta_antes_do_corte(monkeypatch, banco_grande):
    at = _abrir_2022(monkeypatch, banco_grande, "votacao", "tab_nulos_brancos")
    metricas = _metricas(at)
    assert metricas["Total de Outliers de Nulos"] == "1.200"
    assert metricas["Total de Seções Outliers"] == "1.200"
    assert len(_tabela(at, "zscore_nulos")) == 1000
    assert [c.value for c in at.caption if "Exibindo 1.000 de 1.200" in c.value]


def test_detalhes_das_inconsistencias_informam_o_corte(monkeypatch, banco_grande):
    at = _abrir_2022(monkeypatch, banco_grande, "inconsistencias", "tab_inconsistencias")
    assert len(_tabela(at, "codigo", "base_legal")) == 500
    assert [c.value for c in at.caption if "Exibindo 500 de 1.200 ocorrências" in c.value]


def test_integridade_sem_verificacao_nao_afirma_hash_valido(monkeypatch, banco_grande, banco_2022):
    at = _abrir_2022(monkeypatch, banco_grande, "inconsistencias", "tab_integridade")
    metricas = _metricas(at)
    assert metricas["Hash Válido"] == "0" and metricas["Não Verificadas"] == "20.000"
    assert metricas["% Íntegras"] == "-"
    assert not at.success
    assert any("não foi executada" in i.value for i in at.info)


def test_dados_brutos_lista_todos_os_municipios_e_completa_zeros(monkeypatch, banco_grande):
    at = _abrir_2022(monkeypatch, banco_grande, "explorador", "tab_dados_brutos_v2")
    assert len(next(s for s in at.selectbox if s.label == "Município").options) == 601
    at.text_input(key="brutos_v2_zona").input("9").run()
    assert set(_tabela(at, "hora_abertura")["zona"]) == {"0009"}
    at.text_input(key="brutos_v2_secao").input("48").run()
    assert _tabela(at, "hora_abertura")["secao"].tolist() == ["0048"]


def test_explorador_sem_horario_mostra_traco(monkeypatch, banco_2022):
    metricas = _metricas(_abrir_2022(monkeypatch, banco_2022, "explorador", "tab_drilldown"))
    assert metricas["Hora Abertura"] == metricas["Hora Encerramento"] == "-"
    assert not {"None", "nan"} & set(metricas.values())


@pytest.mark.parametrize(("uf", "municipio", "abertura"), [("sp", "71072", 8), ("ac", "01000", 6), ("pe", "30015", 9)])
def test_linha_do_tempo_marca_o_horario_oficial_no_fuso_da_secao(monkeypatch, tmp_path, uf, municipio, abertura):
    from dataurnas.dashboard.paginas import explorador

    dados = dados_grandes(n=1, extremas_13=0, extremas_22=0)
    dados["secoes"] = dados["secoes"].assign(
        uf=uf, municipio=municipio, hora_abertura=f"02/10/2022 0{abertura}:00:02",
        hora_encerramento=f"02/10/2022 {abertura + 9}:05:00", reboots=3)
    _montar_banco(tmp_path / "um.duckdb", dados, com_agregados=False)
    figuras = []
    monkeypatch.setattr(explorador, "show_chart", lambda fig, **_: figuras.append(fig))
    at = _abrir_2022(monkeypatch, tmp_path / "um.duckdb", "explorador", "tab_drilldown")
    linha = next(fig for fig in figuras if fig.layout.shapes)
    assert [s.x0 for s in linha.layout.shapes] == [abertura * 60, (abertura + 9) * 60]
    # The database has no time for each restart: none is drawn, only the count is told
    assert [t.name for t in linha.data] == ["Período de votação"]
    assert any("3 reinício(s)" in c.value and "não guarda" in c.value for c in at.caption)


def test_biometria_desconta_os_liberados_por_codigo(monkeypatch, tmp_path):
    """In 2022 comp_biometrico already includes the voters released by code."""
    dados = dados_grandes(n=10, extremas_13=0, extremas_22=0)
    dados["secoes"] = dados["secoes"].assign(comp_biometrico=200, lib_codigo=50)
    _montar_banco(tmp_path / "bio.duckdb", dados, com_agregados=False)
    at = _abrir_2022(monkeypatch, tmp_path / "bio.duckdb", "biometria", "tab_biometria_timing")
    linha = _tabela(at, "pct_bio").iloc[0]
    assert (linha["biometria"], linha["lib_codigo"], linha["pct_bio"]) == (1500, 500, 75.0)


def test_tabelas_longas_de_biometria_mostram_o_total(monkeypatch, tmp_path):
    dados = dados_grandes(n=1200, extremas_13=0, extremas_22=0)
    dados["secoes"] = dados["secoes"].assign(reboots=1, pct_biometria=0.0)
    _montar_banco(tmp_path / "bio.duckdb", dados, com_agregados=False)
    at = _abrir_2022(monkeypatch, tmp_path / "bio.duckdb", "biometria", "tab_biometria_timing")
    assert max(len(d.value) for d in at.dataframe) == 500
    assert _metricas(at)["Seções com 0% Biometria"] == "1.200"
    assert len([c.value for c in at.caption if "Exibindo 500 de 1.200 seções" in c.value]) == 2


def test_log_nao_lido_fica_fora_das_taxas(monkeypatch, banco_2022, dados_2022):
    from dataurnas.dashboard.filters import Filters
    from dataurnas.dashboard.state import analysis, get_store

    monkeypatch.setenv("DATAURNAS_DB_PATH", str(banco_2022))
    store, f = get_store(), Filters.build(ufs=["rs"])
    s = dados_2022["secoes"].query("uf == 'rs'")
    lido = s[s["votos_log"] > 0]  # in this state only the sections with a reboot had the log read
    assert analysis.reboot_by_state(store, f).loc[0, "pct_reboot"] == 100
    assert analysis.map_state_metrics(store, f).loc[0, "pct_reboots"] == 100
    assert analysis.state_risk_ranking(store, f).loc[0, "pct_reboots"] == 100
    com_sub = (lido["substituicoes"] > 0).mean() * 100
    sub_nao_lido = s[(s["votos_log"] == 0) & (s["substituicoes"] > 0)]
    n = len(lido) + len(sub_nao_lido)  # a recorded replacement is known even without the votes
    assert com_sub > 0
    assert analysis.substitution_by_state(store, f).loc[0, "pct_secoes"] == pytest.approx(
        (s["substituicoes"] > 0).sum() / n * 100, abs=0.01)
    grupos = analysis.substitution_vs_result(store, f).set_index("grupo")["secoes"]
    assert set(grupos.index) == {"com_substituição", "sem_substituição"}
    assert grupos["sem_substituição"] <= (lido["substituicoes"] == 0).sum()
    media = analysis.reserve_vs_normal(store, f).set_index("tipo")["media_reboots"]
    assert media["secao"] == pytest.approx(lido.query("not is_reserva")["reboots"].mean(), abs=1e-4)

    at = _abrir_2022(monkeypatch, banco_2022, "turnos", "tab_comparacao_turnos", ufs=["rs"])
    assert set(_tabela(at, "pct_reboot")["pct_reboot"]) == {100}
    at = _abrir_2022(monkeypatch, banco_2022, "modelos", "tab_modelos", ufs=["rs"])
    assert _tabela(at, "media_reboots", "pct_issues")["media_reboots"].min() >= 1


def test_risco_do_veredicto_ignora_o_filtro_de_severidade(monkeypatch, banco_2022):
    linhas = []
    for filtros in ({}, {"severidades": ["informativa"]}):
        at = _abrir_2022(monkeypatch, banco_2022, "veredicto", "tab_veredicto", turno="1º Turno", **filtros)
        linhas.append([m.value for m in at.markdown if "hash SHA-512" in m.value or "que eleitores aptos" in m.value])
    assert linhas[0] and linhas[0] == linhas[1]


def test_veredicto_calcula_o_cenario_sem_os_grupos_1_e_2(monkeypatch, banco_2022, dados_2022):
    """The conclusion covers every section of groups 1 and 2, and compares like with like."""
    from dataurnas.dashboard.reference import GRUPO_OPERACIONAL, ISSUE_GRUPOS

    at = _abrir_2022(monkeypatch, banco_2022, "veredicto", "tab_veredicto", turno="1º Turno", ufs=["ba"])
    iss = dados_2022["issues"]
    marcadas = set(iss.loc[iss["codigo"].map(ISSUE_GRUPOS) != GRUPO_OPERACIONAL, "secao_id"])
    n = sum(i.startswith("1T/ba/") for i in marcadas)
    v = dados_2022["votos"].query("cargo == 'Presidente' and tipo_voto == 'nominal'")
    v = v[v["secao_id"].str.startswith("1T/ba/")]
    restantes = v[~v["secao_id"].isin(marcadas)].groupby("codigo_candidato")["quantidade"].sum()
    textos = [x.value for x in (*at.info, *at.warning) if "fossem retiradas" in x.value]
    assert len(textos) == 1 and f"todas as {n} seções neste recorte" in textos[0]
    assert f"{abs(restantes[13] - restantes[22]):,}".replace(",", ".") in textos[0]
    assert not any("NÃO teriam capacidade" in s.value for s in at.success)
    assert any("os dados públicos não permitem descartar" in c.value for c in at.caption)


@pytest.mark.parametrize(("retiradas", "sem", "frase"), [
    ("todas", 0, "não sobra voto para comparar"), (1, 0, "ficariam empatados"), (1, -5, "o 22 passaria à frente")])
def test_veredicto_sem_voto_restante_nao_aponta_vencedor(monkeypatch, banco_2022, retiradas, sem, frase):
    from dataurnas.dashboard import analysis, state

    def impacto(store, f, codigos):
        n = int(store.query_df(f"SELECT COUNT(*) AS n FROM secoes s WHERE {f['where']}", f["params"])["n"][0])
        return {"secoes": n if retiradas == "todas" else 1, "comparecimento": 9, "diferenca": 7, "diferenca_sem": sem}

    monkeypatch.setattr(analysis, "diferenca_sem_secoes_com", impacto)
    state.clear_caches()
    try:
        at = _abrir_2022(monkeypatch, banco_2022, "veredicto", "tab_veredicto", turno="1º Turno", ufs=["mg"])
    finally:
        state.clear_caches()
    textos = [x.value for x in (*at.info, *at.warning)]
    assert sum(frase in x for x in textos) == 1
    assert sem < 0 or not any("passaria à frente" in x for x in textos)


def test_veredicto_usa_um_so_adjetivo_para_a_taxa_de_reboot(monkeypatch, banco_2022):
    at = _abrir_2022(monkeypatch, banco_2022, "veredicto", "tab_veredicto", turno="1º Turno")
    linha = next(m.value for m in at.markdown if " reboots em " in m.value and ": taxa " in m.value)
    detalhe = next(c.value for c in at.caption if "de reboots: " in c.value)
    adjetivo = re.search(r": taxa (\w+)", linha).group(1)
    assert f"Taxa {adjetivo} de reboots" in detalhe


def test_candidatos_e_cargos_com_nome(monkeypatch, banco_2022):
    at = _abrir_2022(monkeypatch, banco_2022, "veredicto", "tab_veredicto", turno="1º Turno")
    assert "Soraya Thronicke (UNIÃO)" in list(_tabela(at, "Votos na Base")["Candidato"])
    at = _abrir_2022(monkeypatch, banco_2022, "benford", "tab_benford_v2")
    cargos = set(_tabela(at, "cramers_v", "cargo")["cargo"])
    assert "Deputado Distrital" in cargos and "Cargo 8" not in cargos
    at = _abrir_2022(monkeypatch, banco_2022, "votacao", "tab_votacao")
    tabela = _tabela(at, "nome", "pct")  # both rounds in the sidebar: one contest per round
    assert tabela.groupby("turno")["pct"].sum().round(6).tolist() == [100, 100]
    assert "Luiz Inácio Lula da Silva" in set(tabela["nome"])


@pytest.mark.parametrize(("turno", "avisa"), [("Ambos os Turnos", True), ("1º Turno", False)])
def test_pagina_que_soma_os_turnos_avisa(monkeypatch, banco_2022, turno, avisa):
    at = _abrir_2022(monkeypatch, banco_2022, "modelos", "tab_modelos", turno=turno)
    assert any("somam os dois turnos" in i.value for i in at.info) is avisa


def test_graficos_de_modelo_usam_eixo_de_nomes(monkeypatch, banco_2022):
    from dataurnas.dashboard.paginas import modelos

    figuras = []
    monkeypatch.setattr(modelos, "show_chart", lambda fig, **_: figuras.append(fig))
    _abrir_2022(monkeypatch, banco_2022, "modelos", "tab_modelos")
    assert len(figuras) == 2
    assert all(str(x).startswith("UE20") for fig in figuras for t in fig.data for x in t.x)


def test_erros_por_modelo_comparam_a_mais_antiga_e_a_mais_nova(monkeypatch, banco_2022):
    at = _abrir_2022(monkeypatch, banco_2022, "reserva", "tab_substituicoes_erros")
    legenda = next(c.value for c in at.caption if "a mais antiga" in c.value)
    assert "UE2009, a mais antiga" in legenda and "UE2020, a mais nova" in legenda
    assert not any("Modelos mais antigos tendem" in c.value for c in at.caption)


@pytest.mark.parametrize(("modulo", "funcao"), [
    ("votacao", "tab_nulos_brancos"), ("biometria", "tab_biometria_timing"), ("geografia", "tab_geographic")])
def test_legenda_de_correlacao_nao_conclui_sobre_manipulacao(monkeypatch, banco_2022, modulo, funcao):
    at = _abrir_2022(monkeypatch, banco_2022, modulo, funcao)
    assert any("a falta dela também não a descarta" in c.value for c in at.caption)
    assert not any("isso indica que" in c.value for c in at.caption)


def test_integridade_2022_informa_a_conferencia_e_os_arquivos_ausentes(monkeypatch, banco_2022):
    at = _abrir_2022(monkeypatch, banco_2022, "inconsistencias", "tab_integridade")
    legenda = next(c.value for c in at.caption if "Conferência feita à parte" in c.value)
    assert "944.051 seções" in legenda and "173 arquivos assinados não estão no pacote" in legenda


def test_mapa_exibe_a_coluna_explicada_na_legenda(monkeypatch, banco_2022):
    at = _abrir_2022(monkeypatch, banco_2022, "geografia", "tab_mapa")
    assert any("Z-score da densidade" in c.value for c in at.caption)
    assert "z_density" in _tabela(at, "density_issues").columns


def test_a03_nao_atribui_divergencia_ao_acumulo_do_1_turno(monkeypatch, banco_2022):
    at = _abrir_2022(monkeypatch, banco_2022, "a03", "tab_a03")
    texto = next(m.value for m in at.markdown if "Causa identificada" in m.value)
    assert "eventos de ambos os turnos" not in texto
    assert "só os eventos do dia" in texto


def test_trocar_a_regiao_descarta_a_uf_de_outra_regiao(monkeypatch, banco_2022):
    at = _abrir_2022(monkeypatch, banco_2022, "estados", "tab_estados", ufs=["ba"], municipios=["BA-MUN0"])
    at.multiselect(key="flt_regioes").select("sul").run()
    assert not at.exception
    assert at.multiselect(key="flt_ufs").value == [] and at.multiselect(key="flt_municipios").value == []
    assert set(_tabela(at, "estado")["estado"]) == {"RS"}


def test_comparacao_com_2022_exclui_o_exterior_dos_dois_anos():
    from dataurnas.dashboard import data2026 as d26

    res_uf, t1 = d26.load_resultado_uf(), d26.load_2022_t1_by_uf()
    if res_uf.empty or t1.empty:
        pytest.skip("Parquet de 2022 ou 2026 ausente")
    brasil = res_uf[res_uf["uf"] != d26.UF_EXTERIOR]
    assert len(brasil) < len(res_uf)
    at = AppTest.from_string(
        f"import sys\nsys.path.insert(0, {str(SRC)!r})\n"
        "from dataurnas.dashboard import data2026 as d26\n"
        "from dataurnas.dashboard.paginas import eleicoes_2026\n"
        "eleicoes_2026._comparacao_2022(d26.load_resultado_uf())\n", default_timeout=120).run()
    assert not at.exception
    legenda = next(c.value for c in at.caption if "ordenado pela variação" in c.value)
    assert f"{fmt_pct(brasil['comparecimento'].sum() / brasil['eleitorado'].sum() * 100)} em 2026" in legenda
    assert "sem o exterior" in legenda


def test_pagina_2022_sem_banco_mostra_estado_vazio(monkeypatch, tmp_path):
    from dataurnas.dashboard import state

    monkeypatch.setattr(state, "candidate_db_paths", state.candidate_db_paths)  # undo the script's change below
    script = (
        "import sys\n"
        f"sys.path.insert(0, {str(SRC)!r})\n"
        "from dataurnas.dashboard import state\n"
        "state.candidate_db_paths = lambda: []\n"
        "import dataurnas.dashboard.navigation as nav\n"
        "from dataurnas.dashboard.paginas import estados\n"
        "nav.pagina_2022(estados.tab_estados, 'teste')()\n"
    )
    at = AppTest.from_string(script, default_timeout=60)
    at.run()
    assert not at.exception
    assert any("Banco de 2022 não encontrado" in m.value for m in at.markdown)
