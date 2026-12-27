#!/usr/bin/env python3
"""Sections where the machine refused a program on election day, and what happened next.

On start, the machine checks the TSE signature of each software package (.vst), of the
voting program (vota.of) and, in the 2nd round, of the result media package (turno2.jez).
eventos_nao_info.csv counts the failures by message but does not name the sections. This
script reads their logs in the open data packages and writes one line per section and item:

    falhas_assinatura_programa.py --secoes DIR [--turno 1] [--uf BA] [--saida DIR]

DIR is the output of `pacote_nacional.py processar`: it tells which logs to read (the ones
with WHAT and ERRO lines on election day). The totals must match eventos_nao_info.csv, or
nothing is written.
"""

import argparse
import csv
import re
import sys
import zipfile
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "src"), str(Path(__file__).resolve().parent)]

from confronto_pacote_t2 import HttpRangeFile  # noqa: E402
from midia_resultado_t2 import BASE, CONEXOES, NOME, UFS, ler_membro  # noqa: E402

from dataurnas.analyzer.rdv_recontagem import texto_log  # noqa: E402

DIA = {1: "04/10/2026", 2: "25/10/2026"}
PACOTE = re.compile(r"Falha ao validar assinatura TSE.*?pacote: \(([^)]+)\)")
ARQUIVO = re.compile(r"Erro verificando assinatura do arquivo (\S+) em")
SERIE_MR = re.compile(r"Número de série da MR: (\w+)")
INSTRUCAO = re.compile(r"\. ?(Desligue .+?)\s*$")
EVENTOS = ROOT / "data/parquet/2026/pacote_nacional/eventos_nao_info.csv"
SAIDA = ROOT / "data/parquet/2026/falhas_assinatura"
CAMPOS = ["turno", "uf", "cd_mun", "zona", "secao", "modelo", "item", "ocorrencias", "primeira", "ultima",
          "instrucao", "trocou_urna", "nova_carga", "passou_depois", "pronta_depois", "votos_depois",
          "mr_recusada", "mr_aceita"]


def falhas(texto: str, dia: str) -> list[dict]:
    """One line per refused item on election day, with what the log shows after the last refusal."""
    linhas = [x.split("\t") for x in texto.split("\n") if x.count("\t") > 3]
    modelo, vistas = None, {}
    for i, x in enumerate(linhas):
        if x[4].startswith("Identificação do Modelo"):
            modelo = x[4].split(": ")[1].strip()
        m = PACOTE.search(x[4]) or ARQUIVO.search(x[4])
        if m and x[0][:10] == dia:
            f = vistas.setdefault(m[1], {"modelo": modelo, "item": m[1], "ocorrencias": 0,
                                         "primeira": x[0], "urna": x[2]})
            f["ocorrencias"] += 1
            # the order given to the poll worker is in this line or in the ERRO line next to it
            ordens = [o[1] for y in linhas[max(0, i - 2):i + 3] if (o := INSTRUCAO.search(y[4]))]
            f |= {"ultima": x[0], "i": i, "instrucao": ordens[0] if ordens else ""}
    saida = []
    for f in vistas.values():
        # only for turno2.jez: serial number of the media refused and of the next one the machine read
        series = ([next((m[1] for y in ls if (m := SERIE_MR.search(y[4]))), "")
                   for ls in (linhas[f["i"]::-1], linhas[f["i"]:])] if "turno2" in f["item"] else ["", ""])
        # the file may hold the older log of the machine that replaced this one
        depois = [y for y in linhas[f.pop("i") + 1:] if y[0][:10] == dia]
        urna = f.pop("urna")
        saida.append(f | {
            "trocou_urna": any(y[2] != urna for y in depois),
            "nova_carga": any(y[3] == "SCUE" for y in depois),
            # the log names a program that passes only for the packages, never for vota.of or turno2.jez
            "passou_depois": any(y[2] == urna and f"[{f['item']}] - [SUCESSO]" in y[4] for y in depois),
            "pronta_depois": next((y[0] for y in depois if "pronta para receber votos" in y[4]), ""),
            "votos_depois": sum("O voto do eleitor foi computado" in y[4] for y in depois),
            "mr_recusada": series[0], "mr_aceita": series[1]})
    return saida


def ler(secoes: Path, turno: int, ufs: list[str], logs: Path | None = None) -> list[dict]:
    """Every refusal of the given states; keeps the logs that have one when `logs` is given."""
    import duckdb

    alvo: dict[str, set] = {}
    for uf, *chave in duckdb.connect().execute(
            f"""select uf, cd_mun, zona, secao
                from read_parquet('{secoes}/secoes_*_{turno}.parquet', union_by_name=true)
                where log_linhas_what > 0 and log_linhas_erro > 0""").fetchall():
        alvo.setdefault(uf.upper(), set()).add(tuple(chave))

    def da_uf(uf: str) -> list[dict]:
        url = BASE.format(ano=2026, uf=uf).replace("_2t_", f"_{turno}t_")
        remoto = HttpRangeFile(url)
        achados, lidos = [], 0
        for info in zipfile.ZipFile(remoto).infolist():
            m = NOME.match(info.filename)
            if not m or m.groups()[1:] not in alvo.get(uf, ()):
                continue
            lidos += 1
            texto = texto_log(ler_membro(url, remoto.size, info))
            novas = falhas(texto, DIA[turno])
            if novas and logs:
                (logs / f"{turno}t_{info.filename}.txt").write_text(texto, encoding="utf-8")
            cd_mun, zona, secao = m.groups()[1:]
            achados += [{"turno": turno, "uf": uf, "cd_mun": cd_mun, "zona": zona, "secao": secao} | f
                        for f in novas]
        print(f"{turno}t {uf}: {lidos} logs, {len(achados)} falhas", flush=True)
        if lidos != len(alvo.get(uf, ())):
            raise SystemExit(f"{uf}: read {lidos} logs, expected {len(alvo.get(uf, ()))}: nothing was written")
        return achados

    with ThreadPoolExecutor(CONEXOES) as ex:
        linhas = [x for parte in ex.map(da_uf, ufs) for x in parte]
    return sorted(linhas, key=lambda x: (x["uf"], x["cd_mun"], x["zona"], x["secao"], x["item"]))


def esperadas(turno: int) -> int:
    """Refusals of the round in the national count of messages."""
    with EVENTOS.open(encoding="utf-8") as f:
        return sum(int(x["ocorrencias"]) for x in csv.DictReader(f) if int(x["turno"]) == turno
                   and ("Falha ao validar assinatura TSE" in x["mensagem"] or ARQUIVO.search(x["mensagem"])))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--secoes", type=Path, required=True, help="output directory of pacote_nacional.py")
    ap.add_argument("--turno", type=int, nargs="+", choices=DIA, default=list(DIA))
    ap.add_argument("--uf", nargs="+", type=str.upper, choices=UFS, default=UFS)
    ap.add_argument("--saida", type=Path, default=SAIDA)
    ap.add_argument("--logs", type=Path, help="also keeps the logs with a refusal in this folder")
    args = ap.parse_args()
    nacional = args.uf == UFS and args.turno == list(DIA)
    if not nacional and args.saida == SAIDA:
        ap.error("--uf and --turno need --saida: the default folder holds the national list")
    if args.logs:
        args.logs.mkdir(parents=True, exist_ok=True)
    linhas = []
    for turno in args.turno:
        novas = ler(args.secoes, turno, args.uf, args.logs)
        lidas = sum(x["ocorrencias"] for x in novas)
        if nacional and lidas != esperadas(turno):
            raise SystemExit(f"round {turno}: {lidas} refusals, expected {esperadas(turno)}: nothing was written")
        linhas += novas
    args.saida.mkdir(parents=True, exist_ok=True)
    with (args.saida / "falhas.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, CAMPOS, lineterminator="\n")
        w.writeheader()
        w.writerows(linhas)
    print(len(linhas), "lines;", dict(Counter((x["turno"], x["item"]) for x in linhas)))


if __name__ == "__main__":
    main()
