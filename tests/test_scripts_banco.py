"""scripts/rebuild_db.py and scripts/download_and_build.py: no write lost in the
copies of the database and no failure of the compile thread hidden."""

from __future__ import annotations

import asyncio
import importlib.util
import shutil
import threading
from pathlib import Path
from queue import Queue
from types import SimpleNamespace

import duckdb
import pytest

from dataurnas.database.duckdb_store import DuckDBStore

ROOT = Path(__file__).resolve().parents[1]


def _load(name: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# ----------------------------------------------------------------------
# rebuild_db
# ----------------------------------------------------------------------
def _database_with_pending_wal(path: Path) -> None:
    """A database left by an interrupted process: the last table is only in the .wal file."""
    source = path.with_name("source.duckdb")
    with DuckDBStore(source) as store:
        store._conn.execute("CHECKPOINT")
        store._conn.execute("CREATE TABLE last_write AS SELECT 42 AS n")
        wal = source.with_name(source.name + ".wal")
        assert wal.stat().st_size > 0
        shutil.copy(source, path)
        shutil.copy(wal, path.with_name(path.name + ".wal"))


@pytest.fixture
def rebuild(tmp_path, monkeypatch):
    """rebuild_db.py with a temporary database and no raw files to compile."""
    mod = _load("rebuild_db")
    monkeypatch.setattr(mod, "DEFAULT_DB_PATH", tmp_path / "db.duckdb")
    monkeypatch.setattr(mod, "BACKUP", tmp_path / "backup.duckdb")
    monkeypatch.setattr(mod, "SNAPSHOT", tmp_path / "live.duckdb")
    monkeypatch.setattr(mod, "BatchAnalyzer", lambda raw_dir: SimpleNamespace(
        find_bu_files=lambda: range(900_000), verify_hashes=True))
    monkeypatch.setattr(mod.DuckDBStore, "build_from_bu_files", lambda *a, **k: (0, 0))
    return mod


def test_rebuild_backup_includes_the_writes_still_in_the_wal(rebuild):
    _database_with_pending_wal(rebuild.DEFAULT_DB_PATH)
    rebuild.main()
    con = duckdb.connect(str(rebuild.BACKUP), read_only=True)
    assert con.execute("SELECT n FROM last_write").fetchall() == [(42,)]
    con.close()


def test_rebuild_snapshot_knows_that_the_hashes_were_checked(rebuild):
    rebuild.main()
    with DuckDBStore(rebuild.SNAPSHOT, read_only=True) as store:
        assert store.hashes_verificados() is True


# ----------------------------------------------------------------------
# download_and_build
# ----------------------------------------------------------------------
class _Store:
    """Stand-in for DuckDBStore whose first ``failures`` CHECKPOINT calls fail."""

    def __init__(self, failures: int):
        self.failures, self.saved, self.closed = failures, [], False
        self._conn = self

    def execute(self, sql):
        if sql == "CHECKPOINT" and self.failures:
            self.failures -= 1
            raise duckdb.IOException("No space left on device")
        return SimpleNamespace(fetchone=lambda: (len(self.saved),))

    def insert_rows(self, rows):
        self.saved += [r.secao_id for r in rows]
        return len(rows)

    def registrar_verificacao_hashes(self, *args, **kwargs):
        pass

    def close(self):
        self.closed = True


@pytest.fixture
def builder(monkeypatch):
    """RealtimeBuilder with three sections queued, one per batch, and no real database."""
    mod = _load("download_and_build")
    monkeypatch.setattr(mod, "BATCH_SIZE", 1)
    monkeypatch.setattr(mod, "create_snapshot", lambda store: None)
    monkeypatch.setattr(mod, "extract_rows", lambda result: SimpleNamespace(secao_id=result))
    b = mod.RealtimeBuilder.__new__(mod.RealtimeBuilder)
    b._analyzer = SimpleNamespace(verify_hashes=False, analyze_section=lambda folder, bu_file: bu_file)
    b._queue, b._lock = Queue(), threading.Lock()
    b._compiled = b._errors = b._last_snapshot = b._secoes_anteriores = 0
    b._done, b._terminou, b._existing = False, False, set()
    for i in range(3):
        b._queue.put((None, f"s{i}", f"s{i}"))
    b._thread = threading.Thread(target=b._compile_loop)
    return b


def test_checkpoint_failure_does_not_stop_the_compilation(builder):
    builder._store = _Store(failures=1)
    builder._thread.start()
    builder.finish()
    assert builder._store.saved == ["s0", "s1", "s2"] and builder._store.closed


def test_dead_compile_thread_is_reported_at_the_end(builder, monkeypatch):
    builder._store = _Store(failures=0)
    monkeypatch.setattr(threading, "excepthook", lambda args: None)

    def broken(rows):
        raise SystemExit  # not an Exception: goes through the batch handler and ends the thread

    builder._store.insert_rows = broken
    builder._thread.start()
    with pytest.raises(RuntimeError, match="compilação"):
        builder.finish()
    assert builder._store.closed


def test_run_without_new_sections_keeps_the_recorded_hash_check(builder):
    calls = []
    builder._store = _Store(failures=0)
    builder._store.registrar_verificacao_hashes = lambda *a, **k: calls.append(a)
    builder._queue = Queue()
    builder._thread.start()
    builder.finish()
    assert calls == []


@pytest.mark.parametrize("download, compile_errors, expected", [(0, 0, 0), (2, 0, 4), (0, 3, 3)])
def test_main_counts_the_download_and_compile_errors(monkeypatch, download, compile_errors, expected):
    mod = _load("download_and_build")

    async def turno(builder, pleito, label):
        return download

    monkeypatch.setattr(mod, "download_turno", turno)
    monkeypatch.setattr(mod, "RealtimeBuilder", lambda: SimpleNamespace(
        compile_remaining_from_disk=lambda: None, finish=lambda: None, stats={"errors": compile_errors}))
    assert asyncio.run(mod.main()) == expected


@pytest.mark.parametrize("script", ["download_full", "download_full_2t"])
def test_full_download_counts_a_state_that_failed_entirely(monkeypatch, script):
    mod = _load(script)

    class Manager:
        async def download_state(self, client, api, ciclo, pleito, uf, **kwargs):
            if uf == "ac":
                raise OSError("network")
            return {"downloaded": 1, "errors": 0}

    monkeypatch.setattr(mod, "DownloadManager", Manager)
    assert asyncio.run(mod.download_all()) == 1
