"""Helpers shared by the collectors of scripts/ele2026 and scripts/ele2022.

Standard library only, so any script can import it. The importing script puts
this directory at the END of sys.path: scripts/ele2022 has modules with the
same names as the ones here (fetch_integridade, analisar_certificados).
"""

from __future__ import annotations

import datetime as dt
import fcntl
import functools
import json
import logging
import os
import time
from collections.abc import Callable, Iterator
from pathlib import Path

log = logging.getLogger("coleta_comum")


def prefixo_lote(parts: Path, agora: float) -> str:
    """Prefixo aaaammddhhmmss do lote, sempre maior que o de qualquer parte já
    gravada.

    A consolidação fica com o lote de maior nome de cada seção. Se o relógio
    ou o fuso do processo mudar entre execuções, a hora local pode sair menor
    que a de lotes antigos e a seção refeita perderia para a versão velha;
    nesse caso o prefixo passa a ser o maior existente + 1 s.
    """
    atual = time.strftime("%Y%m%d%H%M%S", time.localtime(agora))
    existentes = [p.name.split("-")[1] for p in parts.glob("secoes-*.parquet")
                  if len(p.name.split("-")) > 2 and p.name.split("-")[1].isdigit()]
    maior = max(existentes, default="")
    if len(maior) == 14 and maior >= atual:
        prox = dt.datetime.strptime(maior, "%Y%m%d%H%M%S") + dt.timedelta(seconds=1)
        return prox.strftime("%Y%m%d%H%M%S")
    return atual


def ufs_perdidas(con, destino: Path, ufs: set[str]) -> list[str]:
    """States of the published table that have no part in this folder.

    The repository ships the national tables but not the parts they came from:
    after collecting one state in a fresh clone, writing the result over the
    published table would erase the other 27.
    """
    if not destino.exists():
        return []
    atuais = con.execute("SELECT DISTINCT uf FROM read_parquet(?)", [str(destino)]).fetchall()
    perdidas = sorted({r[0] for r in atuais} - ufs)
    if perdidas:
        log.error("nada foi gravado: %s tem %d UFs sem partes nesta pasta (%s). Use --saida com "
                  "outra pasta.", destino.name, len(perdidas), ", ".join(perdidas))
    return perdidas


def um_por_vez(consolidar: Callable) -> Callable:
    """Decorator: only one process at a time consolidates the folder given as
    the first argument; the others wait.

    One process per UF is a supported use, and all of them write the same
    <name>.tmp. A name per process would stop them from mixing their bytes, but
    not a slow one from replacing a complete table with the one it built before
    the last UF was written.
    """
    @functools.wraps(consolidar)
    def com_trava(out: Path, *args, **kwargs):
        out.mkdir(parents=True, exist_ok=True)
        fd = os.open(out, os.O_RDONLY)   # the folder itself is locked: no lock file is left
        try:
            fcntl.flock(fd, fcntl.LOCK_EX)
            return consolidar(out, *args, **kwargs)
        finally:
            os.close(fd)   # releases the lock
    return com_trava


def ler_jsonl(caminho: Path) -> Iterator[dict]:
    """Records of a JSONL file, none if the file does not exist.

    A process killed in the middle of a write leaves a cut line. It is skipped
    with a warning instead of stopping every later run: the collectors write
    the checkpoint after the record, so the work behind a cut line is redone.
    """
    if not caminho.exists():
        return
    # a line may be cut in the middle of a multibyte character
    with open(caminho, encoding="utf-8", errors="replace") as fh:
        for n, ln in enumerate(fh, 1):
            if not ln.strip():
                continue
            try:
                r = json.loads(ln)
            except ValueError:
                log.warning("%s: linha %d ilegível, ignorada", caminho, n)
                continue
            yield r


def fechar_linha_cortada(caminho: Path) -> None:
    """End a cut last line with a newline before anything is appended.

    Without it the next record would join the cut line and be lost with it.
    """
    if not caminho.exists() or not caminho.stat().st_size:
        return
    # append mode: never writes over a record another process adds meanwhile
    with open(caminho, "ab+") as fh:
        fh.seek(-1, os.SEEK_END)
        if fh.read(1) != b"\n":
            fh.write(b"\n")
