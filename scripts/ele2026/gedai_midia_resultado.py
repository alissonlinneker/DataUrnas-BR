#!/usr/bin/env python3
"""What the GEDAI station logs keep about the result media that started the 2nd round.

GEDAI is the TSE system that writes the result media (MR). For the 2nd round, that media
carries the turno2.jez package into the machine. This script reads the station logs of the
last package before the vote (25/10/2026) and counts the batches started, the lines that
name a serial number or a hash, and the files that failed to copy:

    gedai_midia_resultado.py --gedai DIR [--saida FILE] [--workers 8]

DIR holds the 28 log_gedai_2t_<UF>_251020261327.zip files of
https://cdn.tse.jus.br/estatistica/sead/eleicoes/eleicoes2026/logsgedai/
"""

import argparse
import io
import json
import re
import zipfile
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PACOTE = "log_gedai_2t_{}_251020261327.zip"
UFS = "AC AL AM AP BA CE DF ES GO MA MG MS MT PA PB PE PI PR RJ RN RO RR RS SC SE SP TO ZZ".split()
DESDE = "20261005"  # the day after the 1st round
COPIA = re.compile(r"dados_temp\\mr\\([^\]]+)")
HASH = re.compile(r"hash|resumo digital|\bsha", re.I)


def contar(texto: str) -> Counter:
    """Events of one station log after the 1st round."""
    c = Counter()
    for linha in texto.split("\n"):
        f = linha.rstrip("\r").split("\t")
        if len(f) < 3 or f[0][6:10] + f[0][3:5] + f[0][:2] < DESDE:
            continue
        m = f[2]
        if q := COPIA.search(m):
            c["copia_falhou:" + q[1]] += 1
        if m.startswith("Início da geração de mídias de resultado") and "VOTA" in m:
            c["lotes_de_mr_iniciados"] += 1
        if m.startswith("Sobrescrevendo mídia de resultado previamente gerada com número de série"):
            c["serie_da_mr_sobrescrita"] += 1
        if m.startswith("Mídia de votação gerada. NS"):
            c["serie_da_midia_de_votacao_gerada"] += 1
        if HASH.search(m) and re.search("turno2|mídia de resultado", m, re.I):
            c["linhas_com_hash_da_mr"] += 1
    return c


def _logs(dados: bytes):
    """Text of every .log inside nested .jez files."""
    z = zipfile.ZipFile(io.BytesIO(dados))
    for n in z.namelist():
        if n.endswith(".log"):
            yield z.read(n).decode("latin-1")
        elif n.endswith(".jez"):
            yield from _logs(z.read(n))


def ler_pacote(caminho: str) -> tuple[int, Counter]:
    total, estacoes = Counter(), 0
    with zipfile.ZipFile(caminho) as z:
        for nome in z.namelist():
            if nome.endswith(".jez"):
                estacoes += 1
                c = sum((contar(t) for t in _logs(z.read(nome))), Counter())
                total += c
                total["estacoes_que_geraram_mr"] += c["lotes_de_mr_iniciados"] > 0
    return estacoes, total


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--gedai", type=Path, required=True)
    ap.add_argument("--saida", type=Path,
                    default=ROOT / "data/parquet/2026/t2/midia_resultado/gedai_resumo.json")
    ap.add_argument("--workers", type=int, default=8)
    a = ap.parse_args()
    pacotes = [a.gedai / PACOTE.format(uf) for uf in UFS]
    if faltam := [p.name for p in pacotes if not p.exists()]:
        raise SystemExit(f"missing packages, nothing was written: {', '.join(faltam)}")
    with ProcessPoolExecutor(a.workers) as ex:
        partes = list(ex.map(ler_pacote, map(str, pacotes)))
    t = sum((c for _, c in partes), Counter())
    r = {"pacotes": len(pacotes), "estacoes": sum(n for n, _ in partes),
         **{k: t[k] for k in ("estacoes_que_geraram_mr", "lotes_de_mr_iniciados", "serie_da_mr_sobrescrita",
                              "serie_da_midia_de_votacao_gerada", "linhas_com_hash_da_mr")},
         "copias_que_falharam": {k.split(":", 1)[1]: n for k, n in t.most_common() if k.startswith("copia_falhou:")},
         "ufs_com_falha_em_turno2": [uf for uf, (_, c) in zip(UFS, partes, strict=True)
                                     if c["copia_falhou:turno2.jez"] or c["copia_falhou:turno2.vsc"]]}
    a.saida.write_text(json.dumps(r, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(r, ensure_ascii=False))


if __name__ == "__main__":
    main()
