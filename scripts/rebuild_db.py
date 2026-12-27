#!/usr/bin/env python3
"""Rebuild do banco DuckDB com parser de logs corrigido (turno-aware).

SEGURANÇA: Faz backup do banco antes de reconstruir.
Os dados raw (181 GB, 27 estados) NÃO são alterados.

Correção: T2 .logjez acumula eventos do T1 (urna não e limpa entre turnos).
O parser agora filtra por turno_date, eliminando:
- Falsos reboots no T2 (abertura T1 contada como reboot)
- hora_abertura incorreta no T2 (data do T1)
- votos_log duplicados no T2
- ~452k issues C06/A03 falsas no T2
"""

import os
import shutil
import sys
import time
import logging
from pathlib import Path

import duckdb

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from dataurnas.database.duckdb_store import DuckDBStore, DEFAULT_DB_PATH
from dataurnas.analyzer.batch import BatchAnalyzer
from dataurnas.config import RAW_DIR

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("rebuild")

BACKUP = DEFAULT_DB_PATH.parent / "eleicoes_2022_BACKUP.duckdb"
SNAPSHOT = DEFAULT_DB_PATH.parent / "eleicoes_2022_live.duckdb"


def proximo_backup(base: Path) -> Path:
    """First free backup name. An existing backup is never overwritten: after an
    interrupted run the live database is already empty, and copying it over the
    backup would destroy the only good copy."""
    destino, n = base, 1
    while destino.exists():
        n += 1
        destino = base.with_name(f"{base.stem}-{n}{base.suffix}")
    return destino


def main():
    # 1. Verificar dados raw no disco
    analyzer = BatchAnalyzer(raw_dir=RAW_DIR)
    bu_files = analyzer.find_bu_files()
    total = len(bu_files)
    logger.info("BUs encontrados no disco: %d", total)

    if total < 900_000:
        logger.error(
            "ABORTANDO: Apenas %d BUs no disco (esperado ~941k). "
            "Verifique se os dados brutos estão intactos em %s",
            total, RAW_DIR,
        )
        sys.exit(1)

    # 2. Backup do banco existente (SEGURANÇA)
    backup = proximo_backup(BACKUP)
    if DEFAULT_DB_PATH.exists():
        logger.info("Fazendo backup: %s -> %s", DEFAULT_DB_PATH.name, backup.name)
        # The last writes may still be in the .wal file, which is not copied
        with duckdb.connect(str(DEFAULT_DB_PATH)) as con:
            con.execute("CHECKPOINT")
        shutil.copy2(str(DEFAULT_DB_PATH), str(backup))
        size_gb = backup.stat().st_size / 1e9
        logger.info("Backup criado com sucesso (%.2f GB)", size_gb)
    else:
        logger.info("Banco ainda não existe, pulando backup")

    # 3. Abrir store e limpar tabelas (dados raw no disco são preservados)
    store = DuckDBStore(DEFAULT_DB_PATH)
    store.clear()
    logger.info("Tabelas do banco limpas. Iniciando rebuild...")

    # 4. Recompilar todas as seções em lotes transacionais
    start = time.time()

    def progress(processados, gravados, erros):
        elapsed = time.time() - start
        rate = processados / (elapsed / 60) if elapsed > 0 else 0
        eta_min = (total - processados) / rate if rate > 0 else 0
        logger.info(
            "Progresso: %d/%d (%.1f%%) | %d ok, %d erros | %.0f/min | ETA: %.1f h",
            processados, total, processados / total * 100,
            gravados, erros, rate, eta_min / 60,
        )

    _, errors = store.build_from_bu_files(
        analyzer, bu_files, batch_size=1000, progress=progress,
    )
    store.registrar_verificacao_hashes(analyzer.verify_hashes)

    # Snapshot para dashboard
    logger.info("Criando snapshot para dashboard...")
    tmp_snapshot = SNAPSHOT.with_suffix(".duckdb.tmp")
    store._conn.execute("CHECKPOINT")  # only the .duckdb file is copied, without the .wal
    shutil.copy2(str(DEFAULT_DB_PATH), str(tmp_snapshot))
    os.replace(tmp_snapshot, SNAPSHOT)
    wal = SNAPSHOT.with_suffix(".duckdb.wal")
    wal.unlink(missing_ok=True)

    elapsed = time.time() - start
    count = store._conn.execute("SELECT COUNT(*) FROM secoes").fetchone()[0]
    t1 = store._conn.execute("SELECT COUNT(*) FROM secoes WHERE turno=1").fetchone()[0]
    t2 = store._conn.execute("SELECT COUNT(*) FROM secoes WHERE turno=2").fetchone()[0]

    # Verificação rápida do fix
    reboots_t2 = store._conn.execute(
        "SELECT COUNT(*) FROM secoes WHERE turno=2 AND reboots > 0"
    ).fetchone()[0]
    total_t2 = t2 or 1
    pct_reboot_t2 = reboots_t2 / total_t2 * 100

    store.close()

    logger.info("=" * 60)
    logger.info("REBUILD COMPLETO em %.1f horas", elapsed / 3600)
    logger.info("Total: %d seções (1T: %d, 2T: %d)", count, t1, t2)
    logger.info("Erros: %d (de %d tentativas)", errors, total)
    logger.info("Reboots T2: %d seções (%.1f%%); antes da correção eram ~96%%", reboots_t2, pct_reboot_t2)
    logger.info("=" * 60)
    if errors:
        sys.exit(1)  # sections with an error are missing from the base

    if backup.exists():
        logger.info("Backup preservado em: %s", backup)


if __name__ == "__main__":
    main()
