#!/usr/bin/env python3
"""Dated inventory of the 2026 open data files published by the TSE.

Lists every resource of the 2026 datasets in the CKAN catalogue (the 56 voting
machine zips are part of it) and records what the server answers to a HEAD
request: status, size, ETag and Last-Modified. No file is downloaded. Comparing
two inventories shows which resources disappeared, appeared or were replaced
between the two dates.

One request at a time, with a pause between requests.

Usage:
  python scripts/ele2026/inventario_tse.py coletar --saida inventario_tse_2026-12-21.csv
  python scripts/ele2026/inventario_tse.py comparar antigo.csv novo.csv
"""

from __future__ import annotations

import argparse
import csv
import json
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

API = "https://dadosabertos.tse.jus.br/api/3/action/package_search?rows=1000"
UA = "Mozilla/5.0 (compatible; open-data-inventory)"
CAMPOS = ["conjunto", "recurso", "url", "status", "tamanho", "etag", "last_modified",
          "criado_no_catalogo", "consultado_em"]


def _abrir(url: str, metodo: str):
    req = urllib.request.Request(url, method=metodo, headers={"User-Agent": UA})
    return urllib.request.urlopen(req, timeout=120)


def recursos_2026(catalogo: dict) -> list[dict]:
    """Unique http resources of the datasets whose name contains 2026."""
    vistos: set[str] = set()
    out = []
    for conjunto in sorted(catalogo["result"]["results"], key=lambda c: c["name"]):
        if "2026" not in conjunto["name"]:
            continue
        for r in conjunto["resources"]:
            url = (r.get("url") or "").strip()
            if not url.startswith("http") or url in vistos:
                continue
            vistos.add(url)
            out.append({"conjunto": conjunto["name"], "recurso": r.get("name") or "", "url": url,
                        "criado_no_catalogo": r.get("created") or ""})
    return out


def consultar(url: str) -> dict:
    """HEAD of one file. HTTP errors are recorded; network errors are retried, then raised."""
    alvo = urllib.parse.quote(url, safe=":/?&=%")
    for tentativa in range(4):
        try:
            with _abrir(alvo, "HEAD") as r:
                status, h = r.status, r.headers
            break
        except urllib.error.HTTPError as e:
            status, h = e.code, e.headers
            break
        except (urllib.error.URLError, TimeoutError, ConnectionError):
            if tentativa == 3:
                raise
            time.sleep(10 * (tentativa + 1))
    return {"status": str(status), "tamanho": h.get("Content-Length") or "",
            "etag": (h.get("ETag") or "").strip('"'), "last_modified": h.get("Last-Modified") or "",
            "consultado_em": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}


def coletar(saida: Path, pausa: float) -> None:
    with _abrir(API, "GET") as r:
        catalogo = json.load(r)
    if catalogo["result"]["count"] > len(catalogo["result"]["results"]):
        raise SystemExit("catalogue has more datasets than one page returned")
    recursos = recursos_2026(catalogo)
    print(f"{len(recursos)} resources", flush=True)
    tmp = saida.with_suffix(".tmp")
    with tmp.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, CAMPOS, lineterminator="\n")
        w.writeheader()
        for r in recursos:
            time.sleep(pausa)
            w.writerow({**r, **consultar(r["url"])})
            f.flush()
    tmp.replace(saida)


def comparar(antigo: list[dict], novo: list[dict]) -> dict[str, list[str]]:
    """URLs that left the catalogue, entered it, stopped answering or changed content."""
    a, b = ({r["url"]: r for r in lado} for lado in (antigo, novo))
    comuns = [u for u in a if u in b]
    chave = ("tamanho", "etag", "last_modified")
    return {
        "fora_do_catalogo": [u for u in a if u not in b],
        "novos": [u for u in b if u not in a],
        "deixaram_de_responder": [u for u in comuns
                                  if a[u]["status"] == "200" and b[u]["status"] != "200"],
        "alterados": [u for u in comuns if a[u]["status"] == b[u]["status"] == "200"
                      and any(a[u][k] != b[u][k] for k in chave)],
    }


def _ler(caminho: Path) -> list[dict]:
    with caminho.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("coletar")
    c.add_argument("--saida", type=Path, required=True)
    c.add_argument("--pausa", type=float, default=1.0, help="seconds between requests")
    d = sub.add_parser("comparar")
    d.add_argument("antigo", type=Path)
    d.add_argument("novo", type=Path)
    a = ap.parse_args()
    if a.cmd == "coletar":
        coletar(a.saida, a.pausa)
    else:
        print(json.dumps(comparar(_ler(a.antigo), _ler(a.novo)), ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
