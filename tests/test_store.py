import importlib.util
from pathlib import Path

import pytest
from conftest import default_log_lines, make_log_7z

from dataurnas.analyzer.batch import BatchAnalyzer
from dataurnas.database.duckdb_store import DuckDBStore
from dataurnas.database.rows import SECOES_COLUMNS, extract_rows


@pytest.fixture
def store(tmp_path):
    s = DuckDBStore(tmp_path / "db" / "t.duckdb")
    yield s
    s.close()


def _counts(store):
    return {
        t: store.query(f"SELECT COUNT(*) AS n FROM {t}")[0]["n"]
        for t in ("secoes", "votos", "issues", "totais_cargo")
    }


def test_build_from_raw(store, raw_tree):
    assert store.build_from_raw(raw_dir=raw_tree, batch_size=2) == 3
    c = _counts(store)
    assert c["secoes"] == 3
    assert c["votos"] == 8 + 8 + 4
    assert c["totais_cargo"] == 2 + 2 + 1
    row = store.query("SELECT * FROM secoes WHERE id = '2T/am/02291/0005/0010'")[0]
    assert row["turno"] == 2
    assert row["fuso_offset"] == -2  # Eirunepé
    assert row["regiao"] == "norte"
    assert row["reboots"] == 0
    assert row["comparecimento"] == 235


def test_reprocessar_e_idempotente(store, raw_tree):
    store.build_from_raw(raw_dir=raw_tree)
    antes = _counts(store)
    an = BatchAnalyzer(raw_dir=raw_tree)
    for bu in an.find_bu_files():
        store._process_section(an, bu.parent, bu_file=bu)
    rows = [extract_rows(an.analyze_section(b.parent, bu_file=b)) for b in an.find_bu_files()]
    store.insert_rows(rows + rows)  # duplicado no mesmo lote
    assert _counts(store) == antes


def test_incremental_pula_existentes(store, raw_tree, monkeypatch):
    sp = raw_tree / "sp" / "71072" / "0001" / "0001"  # the only section without a log
    make_log_7z(sp / "o00406-7107200010001.logjez", default_log_lines())
    store.build_from_raw(raw_dir=raw_tree)
    chamadas = []
    original = BatchAnalyzer.analyze_section

    def espiao(self, section_dir, bu_file=None):
        chamadas.append(bu_file)
        return original(self, section_dir, bu_file=bu_file)

    monkeypatch.setattr(BatchAnalyzer, "analyze_section", espiao)
    assert store.build_incremental(raw_dir=raw_tree) == 3
    assert chamadas == []  # nada reparseado


def test_build_sem_bu_preserva_o_banco(store, raw_tree, tmp_path):
    store.build_from_raw(raw_dir=raw_tree)
    vazio = tmp_path / "vazio"
    vazio.mkdir()
    with pytest.raises(ValueError, match="nenhum arquivo BU"):
        store.build_from_raw(raw_dir=vazio)
    assert _counts(store)["secoes"] == 3


def test_build_sem_bu_decodificado_preserva_o_banco(store, raw_tree):
    store.build_from_raw(raw_dir=raw_tree)
    for bu in raw_tree.rglob("*.bu"):
        bu.write_bytes(b"lixo")
    with pytest.raises(ValueError, match="nenhum BU decodificado"):
        store.build_from_raw(raw_dir=raw_tree)
    assert store.query("SELECT SUM(comparecimento) AS n FROM secoes")[0]["n"] == 3 * 235


def test_build_interrompido_preserva_o_banco(store, raw_tree, monkeypatch):
    store.build_from_raw(raw_dir=raw_tree)

    def interrompe(self, *a, **kw):
        raise KeyboardInterrupt

    monkeypatch.setattr(DuckDBStore, "build_from_bu_files", interrompe)
    with pytest.raises(KeyboardInterrupt):
        store.build_from_raw(raw_dir=raw_tree)
    assert _counts(store)["secoes"] == 3
    assert [p.name for p in store._db_path.parent.glob("*.rebuild*")] == []


def test_build_recusa_2026(store, raw_tree):
    sec = raw_tree / "sp" / "71072" / "0001" / "0001"
    (sec / "o03220sp7107200010001-bu.dat").write_bytes(b"x")
    for build in (store.build_from_raw, store.build_incremental):
        with pytest.raises(ValueError, match="2026"):
            build(raw_dir=raw_tree)


def test_incremental_refaz_secao_incompleta(store, raw_tree):
    """A damaged BU or log must not freeze the section after it is repaired."""
    am = raw_tree / "am" / "02291" / "0005" / "0010"
    log = am / "o00406-0229100050010.logjez"
    bu = am / "o00407-0229100050010.bu"
    bons = log.read_bytes(), bu.read_bytes()
    log.write_bytes(b"lixo")
    bu.write_bytes(b"lixo")
    store.build_from_raw(raw_dir=raw_tree)
    log.write_bytes(bons[0])
    bu.write_bytes(bons[1])
    store.build_incremental(raw_dir=raw_tree)
    linhas = store.query("SELECT comparecimento, votos_log FROM secoes WHERE uf = 'am'")
    assert linhas == [{"comparecimento": 235, "votos_log": 235}] * 2


def test_rebuild_db_nunca_sobrescreve_backup(tmp_path):
    path = Path(__file__).parent.parent / "scripts" / "rebuild_db.py"
    spec = importlib.util.spec_from_file_location("rebuild_db", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    base = tmp_path / "b.duckdb"
    assert mod.proximo_backup(base) == base
    base.write_bytes(b"bom")
    assert mod.proximo_backup(base) == tmp_path / "b-2.duckdb"


def test_download_and_build_para_a_thread_quando_a_pasta_e_recusada(raw_tree):
    path = Path(__file__).parent.parent / "scripts" / "download_and_build.py"
    spec = importlib.util.spec_from_file_location("download_and_build", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    sec = raw_tree / "sp" / "71072" / "0001" / "0001"
    (sec / "o03220sp7107200010001-bu.dat").write_bytes(b"x")
    builder = mod.RealtimeBuilder.__new__(mod.RealtimeBuilder)  # no database, no thread
    builder._analyzer, builder._done = BatchAnalyzer(raw_dir=raw_tree), False
    with pytest.raises(ValueError, match="2026"):
        builder.compile_remaining_from_disk()
    assert builder._done is True


def test_lote_com_erro_e_desfeito(store, raw_tree):
    an = BatchAnalyzer(raw_dir=raw_tree)
    rows = [extract_rows(an.analyze_section(b.parent, bu_file=b)) for b in an.find_bu_files()]
    rows[-1].votos.append(["x"])  # linha inválida
    with pytest.raises(Exception):  # noqa: B017
        store.insert_rows(rows)
    assert _counts(store)["secoes"] == 0


def test_summary_e_filtros(store, raw_tree):
    store.build_from_raw(raw_dir=raw_tree)
    s = store.get_summary()
    assert s["total_secoes"] == 3
    assert s["ufs"] == 2
    assert s["secoes_ok"] + s["secoes_com_issues"] == 3
    assert s["total_eleitores"] == 900
    opts = store.get_filter_options()
    assert opts["turnos"] == [1, 2]
    assert opts["ufs"] == ["am", "sp"]
    df = store.query_df("SELECT * FROM secoes WHERE uf = ?", ["sp"])
    assert len(df) == 1


def test_read_only(tmp_path, raw_tree):
    path = tmp_path / "ro.duckdb"
    with DuckDBStore(path) as s:
        s.build_from_raw(raw_dir=raw_tree)
    with DuckDBStore(path, read_only=True) as ro:
        assert ro.get_summary()["total_secoes"] == 3


def test_colunas_alinhadas_ao_schema(store):
    cols = [r["column_name"] for r in store.query(
        "SELECT column_name FROM information_schema.columns "
        "WHERE table_name = 'secoes' ORDER BY ordinal_position")]
    assert tuple(cols) == SECOES_COLUMNS


def test_build_registra_hashes_nao_verificados(store, raw_tree):
    assert store.hashes_verificados() is None  # banco novo, nada registrado
    store.build_from_raw(raw_dir=raw_tree)
    assert store.hashes_verificados() is False
    meta = store.metadados()
    assert meta["verify_hashes"] == "false"
    assert meta["origem"] == "raw"
    assert meta["atualizado_em"]


def test_build_registra_hashes_verificados(store, raw_tree):
    store.build_from_raw(raw_dir=raw_tree, verify_hashes=True)
    assert store.hashes_verificados() is True


def test_clear_apaga_flag_de_hash(store, raw_tree):
    store.build_from_raw(raw_dir=raw_tree, verify_hashes=True)
    store.clear()
    assert store.hashes_verificados() is None


def test_incremental_sem_novidade_mantem_o_registro_de_hashes(store, raw_tree):
    sp = raw_tree / "sp" / "71072" / "0001" / "0001"  # the only section without a log
    make_log_7z(sp / "o00406-7107200010001.logjez", default_log_lines())
    store.build_from_raw(raw_dir=raw_tree, verify_hashes=True)
    store.build_incremental(raw_dir=raw_tree)  # nothing to compile
    assert store.hashes_verificados() is True


def test_incremental_misto_nao_conta_como_verificado(store, raw_tree):
    store.build_from_raw(raw_dir=raw_tree)  # base sem verificação
    store.build_incremental(raw_dir=raw_tree, verify_hashes=True)
    assert store.hashes_verificados() is False
    # Banco vazio + incremental verificado: toda a base foi verificada
    store.clear()
    store.build_incremental(raw_dir=raw_tree, verify_hashes=True)
    assert store.hashes_verificados() is True
    # Base verificada + carga incremental sem verificação: deixa de ser verificada
    assert store.registrar_verificacao_hashes(False, incremental=True, secoes_anteriores=3) is False
