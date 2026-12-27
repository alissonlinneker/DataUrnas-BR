"""Result media (MR) failures in the 2nd round of 2026, read from the official log packages.

Independent readings, all with HTTP range requests, so no package is downloaded in full:

bloqueios
    Opens the 2nd round logs that have WHAT and ERRO lines on election day and lists the ones
    where the voting program failed to start because the media could not be unmounted
    ("DesmontarMRSemDesabilitar" together with "Falha na execução do aplicativo").
    Needs the section tables written by pacote_nacional.py.
amostra-2022
    Draws logs of the 2nd round of 2022 in every state and counts how many read the voting
    application from the media and how many have any unmount message.
sem-erro
    Opens the log of every section with no error line of any kind on election day (the tables count
    ERRO lines, not messages, so a section with some other error is out) and tells why: the program
    was not started again that day, it started without reading the media, or neither. Also says
    whether the error had been logged before that day. Needs the tables of pacote_nacional.py.
amostra-2026
    Draws logs of the 2nd round of 2026 in every state and crosses, start by start of the voting
    program, reading the media with logging the error.

Usage:
    python scripts/ele2026/midia_resultado_t2.py bloqueios --secoes DIR [--uf SE ES]
    python scripts/ele2026/midia_resultado_t2.py amostra-2022 [--n 40] [--uf AC RR]
    python scripts/ele2026/midia_resultado_t2.py sem-erro --secoes DIR [--uf SE ES]
    python scripts/ele2026/midia_resultado_t2.py amostra-2026 [--n 40] [--uf AC RR]
"""

import argparse
import csv
import json
import random
import re
import statistics
import struct
import sys
import zipfile
import zlib
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "src"), str(Path(__file__).resolve().parent)]

from conferir_acervo_bu import baixar_range  # noqa: E402
from confronto_pacote_t2 import HttpRangeFile  # noqa: E402

from dataurnas.analyzer.rdv_recontagem import texto_log  # noqa: E402

BASE = "https://cdn.tse.jus.br/estatistica/sead/eleicoes/eleicoes{ano}/arqurnatot/bu_imgbu_logjez_rdv_vscmr_{ano}_2t_{uf}.zip"
UFS = ("AC AL AM AP BA CE DF ES GO MA MG MS MT PA PB PE PI PR RJ RN RO RR RS SC SE SP TO ZZ").split()
DIA = "25/10/2026"
ERRO_MR = "Problema ao desmontar a MR"
HORA = "%d/%m/%Y %H:%M:%S"
NOME = re.compile(r"^o0*\d+([a-z]{2})(\d{5})(\d{4})(\d{4})-log\.jez$")
SAIDA = ROOT / "data/parquet/2026/t2/midia_resultado"
CONEXOES = 4  # the TSE server is shared: never open more connections than this


def ler_membro(url: str, tamanho: int, info: zipfile.ZipInfo) -> bytes:
    """One file of a remote zip, checked against the CRC of the zip directory."""
    fim = min(tamanho, info.header_offset + 400 + info.compress_size) - 1
    bruto = baixar_range(url, info.header_offset, fim)
    nome, extra = struct.unpack("<HH", bruto[26:30])
    ini = 30 + nome + extra
    dados = bruto[ini:ini + info.compress_size]
    if info.compress_type == zipfile.ZIP_DEFLATED:
        dados = zlib.decompress(dados, -15)
    if zipfile.crc32(dados) != info.CRC:
        raise OSError(f"CRC mismatch in {info.filename}")
    return dados


def bloqueio(texto: str) -> dict | None:
    """First blocked start on election day: model, time of the failure and time the program opened."""
    linhas = [x.split("\t") for x in texto.split("\n") if x.count("\t") > 3]
    modelo = None
    for i, x in enumerate(linhas):
        if x[4].startswith("Identificação do Modelo"):
            modelo = x[4].split(": ")[1].strip()
        if x[0][:10] != DIA or "DesmontarMRSemDesabilitar" not in x[4]:
            continue
        if not any("Falha na execução do aplicativo" in y[4] for y in linhas[max(0, i - 2):i + 1]):
            continue
        abriu = next((y[0] for y in linhas[i + 1:]
                      if y[3] == "VOTA" and y[4].startswith("Iniciando aplicação")), "")
        return {"modelo": modelo, "falha": x[0], "abriu": abriu}
    return None


def bloqueios(secoes: Path, ufs: list[str]) -> list[dict]:
    """Every blocked start of the given states."""
    import duckdb

    candidatas: dict[str, set] = {}
    for uf, *chave in duckdb.connect().execute(
            f"""select uf, cd_mun, zona, secao
                from read_parquet('{secoes}/secoes_*_2.parquet', union_by_name=true)
                where log_linhas_what > 0 and log_linhas_erro > 0""").fetchall():
        candidatas.setdefault(uf.upper(), set()).add(tuple(chave))
    lidos: Counter = Counter()

    def da_uf(uf: str) -> list[dict]:
        url = BASE.format(ano=2026, uf=uf)
        remoto = HttpRangeFile(url)
        achados = []
        for info in zipfile.ZipFile(remoto).infolist():
            m = NOME.match(info.filename)
            if not m or m.groups()[1:] not in candidatas.get(uf, ()):
                continue
            lidos[uf] += 1
            b = bloqueio(texto_log(ler_membro(url, remoto.size, info)))
            if b:
                cd_mun, zona, secao = m.groups()[1:]
                achados.append({"uf": uf, "cd_mun": cd_mun, "zona": zona, "secao": secao} | b)
        print(uf, len(candidatas.get(uf, ())), "logs,", len(achados), "bloqueios", flush=True)
        return achados

    with ThreadPoolExecutor(CONEXOES) as ex:
        linhas = [x for parte in ex.map(da_uf, ufs) for x in parte]
    esperado = sum(len(candidatas.get(uf, ())) for uf in ufs)
    if lidos.total() != esperado or not all(candidatas.get(uf) for uf in ufs):
        raise SystemExit(f"read {lidos.total()} logs, expected {esperado}: nothing was written")
    return sorted(linhas, key=lambda x: (x["uf"], x["cd_mun"], x["zona"], x["secao"]))


def resumo(linhas: list[dict]) -> dict:
    """Totals per model and minutes until the program opened."""
    espera = [(datetime.strptime(x["abriu"], HORA) - datetime.strptime(x["falha"], HORA)).total_seconds()
              for x in linhas if x["abriu"]]
    return {"secoes": len(linhas), "por_modelo": dict(Counter(x["modelo"] for x in linhas)),
            "abriram_depois": len(espera),
            "segundos_ate_abrir": {"minimo": min(espera), "mediana": statistics.median(espera),
                                   "maximo": max(espera)} if espera else None}


def amostra_2022(n: int, ufs: list[str]) -> dict:
    """Logs of the 2nd round of 2022: the media is read the same way; does the error exist?"""
    def da_uf(uf: str) -> dict:
        url = BASE.format(ano=2022, uf=uf)
        remoto = HttpRangeFile(url)
        logs = sorted((i for i in zipfile.ZipFile(remoto).infolist() if i.filename.endswith(".logjez")),
                      key=lambda i: i.filename)
        total = Counter()
        for info in random.Random("b22" + uf).sample(logs, min(n, len(logs))):
            texto = texto_log(ler_membro(url, remoto.size, info))
            total["logs"] += 1
            total["leram_vota_na_mr"] += "Aplicativo presente na MR [VOTA]" in texto
            total["com_erro_ao_desmontar"] += "desmontar" in texto.lower()
        print(uf, dict(total), flush=True)
        return total

    with ThreadPoolExecutor(CONEXOES) as ex:
        totais = list(ex.map(da_uf, ufs))
    chaves = ("logs", "leram_vota_na_mr", "com_erro_ao_desmontar")
    return {"ufs": len(totais)} | {k: sum(t[k] for t in totais) for k in chaves}


def aberturas(texto: str) -> list[dict]:
    """Every start of the 2nd round voting program: was the media read, and was the error logged?

    GAP reads the media, logs the error (or not) and then asks INIT to run the program, so both
    marks are collected since the previous start or power on.
    """
    achadas, leu, erro = [], False, False
    for x in (ln.split("\t") for ln in texto.split("\n") if ln.count("\t") > 3):
        msg = x[4]
        if x[3] == "GAP" and msg.startswith("Versão da aplicação") or x[3] == "LOGD" and msg.startswith("Início das op"):
            leu = erro = False
        elif x[3] != "GAP":
            continue
        elif msg.startswith("Aplicativo presente na MR [VOTA"):
            leu = True
        elif msg == ERRO_MR:
            erro = True
        elif msg.startswith("Solicitação ao INIT"):
            if "SEGUNDO TURNO" in msg:
                achadas.append({"hora": x[0], "leu_mr": leu, "erro": erro})
            leu = erro = False
    return achadas


def situacao_sem_erro(texto: str) -> dict:
    """Why a section has no error line on election day, and whether it had one before that day."""
    dias = {ln[:10] for ln in texto.split("\n") if f"\t{ERRO_MR}\t" in f"{ln}\t"}
    no_dia = [a for a in aberturas(texto) if a["hora"][:10] == DIA]
    motivo = ("não reabriu o programa no dia" if not no_dia
              else "leu a mídia no dia e não registrou o erro" if any(a["leu_mr"] for a in no_dia)
              else "reabriu no dia sem ler a mídia")
    return {"erro_antes": bool(dias - {DIA}), "motivo": motivo}


def sem_erro(secoes: Path, ufs: list[str]) -> dict:
    """Reads the log of every section with no ERRO line on election day and tells why."""
    import duckdb

    alvo: dict[str, set] = {}
    for uf, *chave in duckdb.connect().execute(
            f"""select uf, cd_mun, zona, secao
                from read_parquet('{secoes}/secoes_*_2.parquet', union_by_name=true)
                where tem_log and log_linhas_erro = 0""").fetchall():
        alvo.setdefault(uf.upper(), set()).add(tuple(chave))

    def da_uf(uf: str) -> Counter:
        url = BASE.format(ano=2026, uf=uf)
        remoto = HttpRangeFile(url)
        total = Counter()
        for info in zipfile.ZipFile(remoto).infolist():
            m = NOME.match(info.filename)
            if m and m.groups()[1:] in alvo.get(uf, ()):
                s = situacao_sem_erro(texto_log(ler_membro(url, remoto.size, info)))
                total[s["motivo"], s["erro_antes"]] += 1
        print(uf, len(alvo.get(uf, ())), "sem erro no dia,", total.total(), "lidas", flush=True)
        return total

    with ThreadPoolExecutor(CONEXOES) as ex:
        total = sum(ex.map(da_uf, ufs), Counter())
    esperado = sum(len(alvo.get(uf, ())) for uf in ufs)
    if total.total() != esperado:
        raise SystemExit(f"read {total.total()} logs, expected {esperado}: nothing was written")
    return {"secoes_sem_linha_de_erro_no_dia": esperado,
            "com_erro_antes": sum(n for (_, antes), n in total.items() if antes),
            "sem_erro_em_nenhum_dia": sum(n for (_, antes), n in total.items() if not antes),
            "por_motivo": [{"motivo": m, "erro_antes": a, "secoes": n} for (m, a), n in total.most_common()]}


def amostra_2026(n: int, ufs: list[str]) -> dict:
    """Sample of 2nd round logs of 2026: is the error tied to reading the media?"""
    def da_uf(uf: str) -> Counter:
        url = BASE.format(ano=2026, uf=uf)
        remoto = HttpRangeFile(url)
        logs = sorted((i for i in zipfile.ZipFile(remoto).infolist() if NOME.match(i.filename)),
                      key=lambda i: i.filename)
        total = Counter()
        for info in random.Random("b26" + uf).sample(logs, min(n, len(logs))):
            total["logs"] += 1
            for a in aberturas(texto_log(ler_membro(url, remoto.size, info))):
                total["leu_mr" if a["leu_mr"] else "nao_leu_mr", "com_erro" if a["erro"] else "sem_erro"] += 1
        print(uf, dict(total), flush=True)
        return total

    with ThreadPoolExecutor(CONEXOES) as ex:
        total = sum(ex.map(da_uf, ufs), Counter())
    return {"ufs": len(ufs), "logs": total["logs"],
            "aberturas": {leu: {e: total[leu, e] for e in ("com_erro", "sem_erro")} for leu in ("leu_mr", "nao_leu_mr")}}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="modo", required=True)
    b = sub.add_parser("bloqueios")
    s = sub.add_parser("sem-erro")
    for p in (b, s):
        p.add_argument("--secoes", type=Path, required=True, help="output directory of pacote_nacional.py")
    a = sub.add_parser("amostra-2022")
    c = sub.add_parser("amostra-2026")
    for p in (a, c):
        p.add_argument("--n", type=int, default=40, help="logs per state")
    for p in (a, b, c, s):
        p.add_argument("--uf", nargs="+", type=str.upper, choices=UFS, default=UFS)
        p.add_argument("--saida", type=Path, default=SAIDA)
    args = ap.parse_args()
    if args.uf != UFS and args.saida == SAIDA:
        ap.error("--uf needs --saida: the default folder holds the national result")
    args.saida.mkdir(parents=True, exist_ok=True)
    if args.modo == "bloqueios":
        linhas = bloqueios(args.secoes, args.uf)
        with (args.saida / "bloqueios.csv").open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, ["uf", "cd_mun", "zona", "secao", "modelo", "falha", "abriu"],
                               lineterminator="\n")
            w.writeheader()
            w.writerows(linhas)
        r = resumo(linhas)
    elif args.modo == "sem-erro":
        r = sem_erro(args.secoes, args.uf)
    else:
        r = (amostra_2022 if args.modo == "amostra-2022" else amostra_2026)(args.n, args.uf)
    nome = args.modo.replace("-", "_")
    (args.saida / f"{nome}_resumo.json").write_text(
        json.dumps(r, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(r, ensure_ascii=False))


if __name__ == "__main__":
    main()
