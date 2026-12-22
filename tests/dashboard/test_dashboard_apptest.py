"""Smoke test do app com streamlit.testing (página inicial de 2026 e todas as páginas de 2022)."""

import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "src"
sys.path.insert(0, str(SRC))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from test_aggregates_equivalencia import _dados_sinteticos, _montar_banco  # noqa: E402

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
        f"from dataurnas.dashboard.pages import {modulo}\n"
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
    pct = f"{(s['reboots'] > 0).mean() * 100:.1f}%".replace(".", ",")
    por_evento = f"{s['reboots'].sum() / len(s) * 100:.1f}%".replace(".", ",")
    assert pct != por_evento
    at = _abrir_2022(monkeypatch, banco_2022, "veredicto", "tab_veredicto", turno="1º Turno")
    linhas = [m.value for m in at.markdown if " reboots" in m.value and "das seções" in m.value]
    assert linhas and all(f"({pct} das seções)" in ln for ln in linhas)


def test_cache_das_analises_muda_com_o_banco(banco_2022, tmp_path):
    from dataurnas.dashboard.state import CachedAnalysis, DashboardStore

    copia = tmp_path / "db.duckdb"
    copia.write_bytes(banco_2022.read_bytes())
    antes = CachedAnalysis._versao(DashboardStore(None, str(copia)))
    copia.write_bytes(banco_2022.read_bytes() + b"x")
    assert CachedAnalysis._versao(DashboardStore(None, str(copia))) != antes


def test_pagina_2022_sem_banco_mostra_estado_vazio(monkeypatch, tmp_path):
    script = (
        "import sys\n"
        f"sys.path.insert(0, {str(SRC)!r})\n"
        "from dataurnas.dashboard import state\n"
        "state.candidate_db_paths = lambda: []\n"
        "import dataurnas.dashboard.navigation as nav\n"
        "from dataurnas.dashboard.pages import estados\n"
        "nav.pagina_2022(estados.tab_estados, 'teste')()\n"
    )
    at = AppTest.from_string(script, default_timeout=60)
    at.run()
    assert not at.exception
    assert any("Banco de 2022 não encontrado" in m.value for m in at.markdown)
