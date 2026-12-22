import pytest
from click.testing import CliRunner

from dataurnas import __version__, cli


@pytest.fixture
def runner():
    return CliRunner()


def test_help(runner):
    res = runner.invoke(cli.main, ["--help"])
    assert res.exit_code == 0
    for cmd in ("download", "analyze", "db", "dashboard"):
        assert cmd in res.output


def test_version(runner):
    res = runner.invoke(cli.main, ["--version"])
    assert res.exit_code == 0
    assert res.output.strip() == f"dataurnas {__version__}"


def test_uf_invalida_e_rejeitada(runner):
    res = runner.invoke(cli.main, ["download", "state", "xx"])
    assert res.exit_code != 0
    assert "xx" in res.output


def test_analyze_bu(runner, tmp_path, bu_bytes):
    path = tmp_path / "o00406-1.bu"
    path.write_bytes(bu_bytes)
    res = runner.invoke(cli.main, ["analyze", "bu", str(path)])
    assert res.exit_code == 0, res.output
    assert "Presidente" in res.output
    assert "Nenhuma inconsistência detectada." in res.output
    assert "None" not in res.output


@pytest.mark.parametrize("args", [
    ["state", "ac", "--ciclo", "ele2026", "--pleito", "3220"],
    ["sample", "--pleito", "3221"],
])
def test_download_recusa_2026(runner, args):
    res = runner.invoke(cli.main, ["download", *args])
    assert res.exit_code == 1
    assert "scripts/ele2026" in res.output


@pytest.mark.parametrize("args", [["state", "df"], ["sample", "--estados", "df"]])
@pytest.mark.parametrize(("erros", "saida"), [(0, 0), (1, 1)])
def test_download_com_erro_termina_com_codigo_diferente_de_zero(
        runner, monkeypatch, args, erros, saida):
    async def falso(self, *a, **kw):
        return {"downloaded": 0, "errors": erros}

    monkeypatch.setattr(cli.DownloadManager, "download_state", falso)
    monkeypatch.setattr(cli.DownloadManager, "download_sample", falso)
    res = runner.invoke(cli.main, ["download", *args])
    assert res.exit_code == saida, res.output
    assert '"downloaded": 0' in res.output
    assert ("download incompleto" in res.output) is bool(erros)


def test_analyze_hashes_nao_aprova_o_que_nao_conferiu(runner, tmp_path):
    assert runner.invoke(cli.main, ["analyze", "hashes", str(tmp_path / "nao")]).exit_code != 0
    res = runner.invoke(cli.main, ["analyze", "hashes", str(tmp_path)])
    assert "Arquivos com hash conferido: 0" in res.output
    assert "corretos" not in res.output and "E01" in res.output


def test_analyze_log_filtra_o_dia_do_turno(runner, raw_tree):
    log = raw_tree / "am" / "02291" / "0005" / "0010" / "o00407-0229100050010.logjez"
    res = runner.invoke(cli.main, ["analyze", "log", str(log)])
    assert res.exit_code == 0, res.output
    assert "Abertura: 30/10/2022" in res.output


def test_db_build_sem_bu_termina_com_erro(runner, tmp_path, monkeypatch):
    from dataurnas.database import duckdb_store

    monkeypatch.setattr(duckdb_store.DuckDBStore.__init__, "__defaults__",
                        (tmp_path / "s.duckdb", False))
    monkeypatch.setattr(duckdb_store.DuckDBStore.build_from_raw, "__defaults__",
                        (tmp_path / "raw", 500, False))
    res = runner.invoke(cli.main, ["db", "build"])
    assert res.exit_code == 1
    assert "nenhum arquivo BU" in res.output


def test_analyze_section(runner, raw_tree):
    sec = raw_tree / "am" / "02291" / "0005" / "0010"
    res = runner.invoke(cli.main, ["analyze", "section", str(sec), "--no-hashes"])
    assert res.exit_code == 0, res.output
    assert "1º turno" in res.output and "2º turno" in res.output


def test_analyze_batch_grava_json(runner, raw_tree, tmp_path, monkeypatch):
    from dataurnas.analyzer import batch

    monkeypatch.setattr(batch.BatchAnalyzer.__init__, "__defaults__", (raw_tree, False))
    out = tmp_path / "rel.json"
    res = runner.invoke(cli.main, ["analyze", "batch", "-o", str(out)])
    assert res.exit_code == 0, res.output
    relatorio = out.read_text(encoding="utf-8")
    assert relatorio.startswith("{")
    # A wrong or empty state must not replace the report with an empty one
    for uf in ("sao", "rj"):
        res = runner.invoke(cli.main, ["analyze", "batch", "--uf", uf, "-o", str(out)])
        assert res.exit_code != 0
        assert out.read_text(encoding="utf-8") == relatorio


def test_db_stats_sem_banco(runner, tmp_path, monkeypatch):
    from dataurnas.database import duckdb_store

    monkeypatch.setattr(duckdb_store, "DEFAULT_DB_PATH", tmp_path / "nao.duckdb")
    res = runner.invoke(cli.main, ["db", "stats"])
    assert res.exit_code == 0
    assert "Banco não encontrado" in res.output


def test_db_stats_somente_leitura(runner, tmp_path, raw_tree, monkeypatch):
    from dataurnas.database import duckdb_store

    path = tmp_path / "s.duckdb"
    with duckdb_store.DuckDBStore(path) as s:
        s.build_from_raw(raw_dir=raw_tree)
    monkeypatch.setattr(duckdb_store, "DEFAULT_DB_PATH", path)
    res = runner.invoke(cli.main, ["db", "stats"])
    assert res.exit_code == 0, res.output
    assert "Total de seções: 3" in res.output
