#!/usr/bin/env python3
"""Manual voter releases with no identified poll worker, from a sample of 2026 logs.

When the fingerprint of a voter is not accepted, the poll worker types a personal
datum of the voter and then puts his or her own finger on the reader. The VOTA
application logs one of three outcomes before "Eleitor foi habilitado":

  Mesário N habilitou o eleitor             finger of a registered poll worker
  Não encontrou digital coletada em nenhum dos arquivos, vai salvar a digital
  em novo arquivo.                          unknown finger, stored for later
  Digital coletada bate com uma digital gravada após o registro inicial de
  mesário. Não é possível associar a habilitação a um mesário.
                                            unknown finger seen before in the section

The last two release the voter without saying who authorized it. Each release is
classified by its own messages. The first version of this count subtracted the
"Mesário N habilitou" lines from the releases by biography of the BU, cut at
zero; that figure is kept in the summary for comparison.

Samples (sections in Brazil with a decoded BU, drawn with random.sample):
  original   500 sections per round, seeds 20261220 and 20261221
  ampliada   5,000 sections, seed 20261222, the same sections in both rounds

Questions about the enlarged sample, fixed before it was downloaded. F is the
share of the manual releases of a section with no identified poll worker, and
share 13 is 13 / (13 + 22). Weighted least squares with municipality and machine
model effects (municipality absorbs the state) and log of eligible voters;
weights are the manual releases, errors clustered by municipality, Holm
correction over the six tests:
  1-2. share 13 on F, in each round
  3.   change in share 13 between the rounds on the change in F
  4-5. turnout on F, in each round
  6.   change in turnout between the rounds on the change in F
Variants, reported and not used to choose: state effects instead of municipality,
and unidentified releases per 100 voters next to the identified ones.

The section logs are read inside the national zips of the TSE with HTTP Range,
one connection at a time. Only counts are written: voter and poll worker numbers
stay in memory. A run that stops continues from the partial file.

Usage:
  python scripts/ele2026/liberacao_manual_amostra.py coletar --amostra original [--trava DIR]
  python scripts/ele2026/liberacao_manual_amostra.py coletar --amostra ampliada [--trava DIR]
  python scripts/ele2026/liberacao_manual_amostra.py resumir
"""

from __future__ import annotations

import argparse
import contextlib
import json
import math
import random
import re
import sys
import time
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
for _p in (str(ROOT / "src"), str(ROOT / "scripts" / "ele2026")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from zeresima import DATA, NOME_RE, URL, baixar_range, membro, membros_log  # noqa: E402

DADOS = ROOT / "data" / "parquet" / "2026"
SAIDA = DADOS / "liberacao_manual"
SEMENTE_ORIGINAL = {1: 20261220, 2: 20261221}
SEMENTE_AMPLIADA = 20261222
N_ORIGINAL, N_AMPLIADA = 500, 5000
CHAVE = ["uf", "cd_mun", "zona", "secao"]
LOTE = 40                       # members read before the lock is released
FOLGA = 1024                    # local header name and extra field, bounded generously

RE_HABILITOU = re.compile(r"Mesário \d+ habilitou o eleitor")
RE_REGISTRADO = re.compile(r"Mesário (\d+) registrado")
RE_MODELO = re.compile(r"Identificação do Modelo de Urna: (UE\d{4})")


# ---------------------------------------------------------------------------
# Sample
# ---------------------------------------------------------------------------

def quadro(turno: int) -> list[tuple]:
    """Sections in Brazil with a decoded BU: (uf, mun, zone, section, manual, turnout)."""
    arq = DADOS / ("secoes_2026.parquet" if turno == 1 else "t2/secoes_t2.parquet")
    return duckdb.sql(f"""
        select lower(uf), cd_mun::int, zona::int, secao::int,
               habilitados_biografia::int, comparecimento::int
        from '{arq}' where lower(uf) <> 'zz' and habilitados_biografia is not null
          and comparecimento > 0 order by 1, 2, 3, 4""").fetchall()


def sortear(amostra: str, turno: int) -> list[tuple]:
    """Keys of the sampled sections, in draw order."""
    q = quadro(turno)
    if amostra == "original":
        return [k[:4] for k in random.Random(SEMENTE_ORIGINAL[turno]).sample(q, N_ORIGINAL)]
    outro = {k[:4] for k in quadro(3 - turno)}
    comum = [k[:4] for k in q if k[:4] in outro]
    return random.Random(SEMENTE_AMPLIADA).sample(comum, N_AMPLIADA)


# ---------------------------------------------------------------------------
# Log
# ---------------------------------------------------------------------------

def contar(texto: str, turno: int) -> dict:
    """Manual releases of one section log on the round day, by outcome.

    Repeated lines are counted once: the log of a replaced machine can carry the
    lines of the previous one.
    """
    r = dict.fromkeys(("votos_log", "manual_log", "com_mesario", "digital_nova",
                       "digital_repetida", "sem_mensagem", "sem_registro_previo",
                       "linhas_habilitou"), 0)
    vistos: set[str] = set()
    registrados: set[str] = set()
    urnas: set[str] = set()
    modelo = desfecho = None
    manual = False
    for ln in texto.split("\n"):
        ln = ln.rstrip("\r")
        p = ln.split("\t")
        if len(p) < 5 or not p[0].startswith(DATA[turno]) or ln in vistos:
            continue
        vistos.add(ln)
        msg = p[4]
        if m := RE_MODELO.match(msg):
            modelo = m[1]
        if p[3] != "VOTA":
            continue
        if msg.startswith("Identificador do eleitor digitado pelo mesário"):
            manual, desfecho = False, None
        elif msg == "Solicita digital do mesário":
            manual, desfecho = True, None
        elif RE_HABILITOU.match(msg):
            desfecho = "com_mesario"
            r["linhas_habilitou"] += 1
        elif "vai salvar a digital em novo arquivo" in msg:
            desfecho = "digital_nova"
        elif "Não é possível associar a habilitação a um mesário" in msg:
            desfecho = "digital_repetida"
        elif msg == "Eleitor foi habilitado":
            if manual:
                r["manual_log"] += 1
                r[desfecho or "sem_mensagem"] += 1
                r["sem_registro_previo"] += not registrados and desfecho != "com_mesario"
            manual, desfecho = False, None
        elif msg == "O voto do eleitor foi computado":
            r["votos_log"] += 1
            urnas.add(p[2])
        elif m := RE_REGISTRADO.match(msg):
            registrados.add(m[1])
    r["mesarios_registrados"] = len(registrados)
    r["urnas_com_voto"] = len(urnas)
    r["modelo_urna"] = modelo
    return r


@contextlib.contextmanager
def trava(caminho: Path | None):
    """Shared lock (a directory) held while the TSE is being read."""
    if caminho is None:
        yield
        return
    while True:
        try:
            caminho.mkdir()
            break
        except FileExistsError:
            time.sleep(2)
    try:
        yield
    finally:
        caminho.rmdir()


def cmd_coletar(a: argparse.Namespace) -> None:
    from dataurnas.analyzer.rdv_recontagem import texto_log

    a.parcial.mkdir(parents=True, exist_ok=True)
    parcial = a.parcial / f"{a.amostra}.jsonl"
    feitos = set()
    if parcial.exists():
        linhas = parcial.read_text().split("\n")
        if linhas[-1]:           # line cut by an interrupted write
            parcial.write_text("\n".join(linhas[:-1]) + "\n")
        feitos = {(d["turno"], *(d[c] for c in CHAVE)) for d in map(json.loads, linhas[:-1])}
    for turno in (1, 2):
        por_uf: dict[str, set] = {}
        for k in sortear(a.amostra, turno):
            if (turno, *k) not in feitos:
                por_uf.setdefault(k[0], set()).add(k)
        for uf, chaves in sorted(por_uf.items()):
            url = URL.format(t=turno, uf=uf.upper())
            with trava(a.trava):
                tamanho, _, logs = membros_log(uf.upper(), turno)
            alvo = []
            for info in logs:
                k = (uf, *map(int, NOME_RE.match(info[0]).groups()[2:]))
                if k in chaves:
                    alvo.append((k, info))
            falta = len(chaves) - len({k for k, _ in alvo})
            print(time.strftime("%H:%M:%S"), turno, uf, len(alvo), "logs, missing:", falta,
                  flush=True)
            for i in range(0, len(alvo), LOTE):
                with trava(a.trava), parcial.open("a") as f:
                    for k, info in alvo[i:i + LOTE]:
                        fim = info[1] + 30 + len(info[0]) + FOLGA + info[2]
                        dados = baixar_range(url, info[1], fim, tamanho, limite_s=20)
                        texto = texto_log(membro(dados, info[1], info))
                        if not texto:
                            raise ValueError(f"unreadable log {info[0]}")
                        linha = {"turno": turno, **dict(zip(CHAVE, k, strict=True)),
                                 **contar(texto, turno)}
                        f.write(json.dumps(linha) + "\n")
                time.sleep(3)    # lets another reader take the lock


# ---------------------------------------------------------------------------
# Estimates
# ---------------------------------------------------------------------------

def razao(num: pd.Series, den: pd.Series, n_quadro: int) -> dict:
    """Ratio estimate with the section as cluster (linearized variance) and 95% interval."""
    n, total = len(num), float(den.sum())
    p = float(num.sum()) / total
    res = num - p * den
    var = (1 - n / n_quadro) * n / (n - 1) * float((res ** 2).sum()) / total ** 2
    ep = math.sqrt(var)
    return {"secoes": n, "liberacoes_manuais": int(total), "sem_mesario": int(num.sum()),
            "fracao": p, "erro_padrao": ep, "ic95": [p - 1.96 * ep, p + 1.96 * ep]}


def regressao(d: pd.DataFrame, y: str, xs: list[str], efeito: str, peso: str,
              modelo: str = "modelo_urna") -> dict:
    """Weighted least squares with one absorbed effect; errors clustered by municipality.

    The minimum detectable effect is the coefficient seen with 80% power in a
    two-sided 5% test: 2.80 standard errors.
    """
    d = d.dropna(subset=[y, *xs, peso, modelo, "log_aptos"])
    d = d[d[peso] > 0]
    d = d[d.groupby(efeito)[y].transform("size") > 1]
    w = d[peso].to_numpy(float)
    dummies = pd.get_dummies(d[modelo], drop_first=True, dtype=float)
    m = np.column_stack([d[y], d[xs], d["log_aptos"], dummies]).astype(float)
    g = pd.factorize(d[efeito])[0]
    sw = np.bincount(g, w)
    m -= np.column_stack([np.bincount(g, w * c) / sw for c in m.T])[g]
    yy, x = m[:, 0], m[:, 1:]
    inv = np.linalg.pinv((x * w[:, None]).T @ x)
    b = inv @ (x * w[:, None]).T @ yy
    e = yy - x @ b
    c = pd.factorize(d["municipio"])[0]
    nc = c.max() + 1
    s = np.column_stack([np.bincount(c, w * e * col) for col in x.T])
    v = inv @ (s.T @ s) @ inv * nc / (nc - 1)
    out = {"secoes": len(d), "municipios": int(nc)}
    for i, nome in enumerate(xs):
        ep = math.sqrt(v[i, i])
        out[nome] = {"coef": float(b[i]), "erro_padrao": ep,
                     "ic95": [float(b[i]) - 1.96 * ep, float(b[i]) + 1.96 * ep],
                     "p": math.erfc(abs(b[i]) / ep / math.sqrt(2)), "efeito_minimo": 2.80 * ep}
    return out


def holm(ps: list[float]) -> list[float]:
    """Holm step-down adjusted p-values."""
    out, maior = [0.0] * len(ps), 0.0
    for pos, i in enumerate(sorted(range(len(ps)), key=ps.__getitem__)):
        maior = max(maior, min(1.0, ps[i] * (len(ps) - pos)))
        out[i] = maior
    return out


def ler_bus() -> pd.DataFrame:
    """BU figures of the sections, both rounds: turnout, manual releases, votes for 13 and 22."""
    base = "lower(uf) uf, cd_mun::int cd_mun, zona::int zona, secao::int secao"
    return pd.concat([
        duckdb.sql(f"""
          with v as (select {base}, sum(votos) filter (numero = 13) v13,
                       sum(votos) filter (numero = 22) v22
                     from '{DADOS}/votos_presidente_2026.parquet'
                     where tipo_voto = 'nominal' group by all),
               s as (select 1 turno, {base}, aptos, comparecimento,
                       habilitados_biografia::int manual_bu from '{DADOS}/secoes_2026.parquet')
          select s.*, coalesce(v13, 0) v13, coalesce(v22, 0) v22
          from s left join v using (uf, cd_mun, zona, secao)""").df(),
        duckdb.sql(f"""select 2 turno, {base}, aptos, comparecimento,
                         habilitados_biografia::int manual_bu, v13, v22
                       from '{DADOS}/t2/secoes_t2.parquet'""").df()])


def associacoes(d: pd.DataFrame) -> dict:
    """The six tests and the variants. Coefficients in points per 10 points of F."""
    d = d.copy()
    d["municipio"] = d.uf + d.cd_mun.astype(str)
    d["log_aptos"] = np.log(d.aptos)
    d["F"] = 10 * d.sem_mesario / d.manual_log.where(d.manual_log > 0)
    d["voto13"] = 100 * d.v13 / (d.v13 + d.v22).where(d.v13 + d.v22 > 0)
    d["comparecimento_pct"] = 100 * d.comparecimento / d.aptos
    d["sem_por_100"] = 100 * d.sem_mesario / d.comparecimento
    d["com_por_100"] = 100 * d.com_mesario / d.comparecimento
    a, b = (d[d.turno == t].set_index(CHAVE) for t in (1, 2))
    dif = b.join(a[["F", "voto13", "comparecimento_pct", "sem_por_100", "com_por_100",
                    "manual_log"]].add_suffix("_1"), how="inner")
    # Exploratory, added after the six tests were read: first round releases cannot
    # have produced second round votes, so a slope here comes from the section itself.
    cruzado = regressao(dif.reset_index(), "voto13", ["F_1"], "municipio", "manual_log_1")
    for c in ("F", "voto13", "comparecimento_pct", "sem_por_100", "com_por_100"):
        dif[c] -= dif[c + "_1"]
    dif["manual_log"] = (dif.manual_log * dif.manual_log_1
                         / (dif.manual_log + dif.manual_log_1).replace(0, np.nan))
    bases = {"turno1": a.reset_index(), "turno2": b.reset_index(),
             "mudanca": dif.reset_index()}
    testes = {f"{y}_{nome}": (base, y) for y in ("voto13", "comparecimento_pct")
              for nome, base in bases.items()}
    out = {k: {"principal": regressao(base, y, ["F"], "municipio", "manual_log"),
               "efeito_de_uf": regressao(base, y, ["F"], "uf", "manual_log"),
               "por_100_votantes": regressao(base, y, ["sem_por_100", "com_por_100"],
                                             "municipio", "comparecimento")}
           for k, (base, y) in testes.items()}
    ajustados = holm([r["principal"]["F"]["p"] for r in out.values()])
    for r, p in zip(out.values(), ajustados, strict=True):
        r["principal"]["F"]["p_holm"] = p
    out["exploratorio_voto13_turno2_sobre_F_do_turno1"] = {"principal": cruzado}
    return out


def cmd_resumir(a: argparse.Namespace) -> None:
    bus = ler_bus()
    partes = []
    for nome in ("original", "ampliada"):
        x = pd.read_json(a.parcial / f"{nome}.jsonl", lines=True)
        x.insert(0, "amostra", nome)
        partes.append(x)
    d = pd.concat(partes, ignore_index=True)
    n = len(d)
    d = d.merge(bus, on=["turno", *CHAVE], validate="many_to_one")
    assert len(d) == n and not d.duplicated(["amostra", "turno", *CHAVE]).any()
    d["sem_mesario"] = d.digital_nova + d.digital_repetida + d.sem_mensagem
    res: dict = {}
    for (nome, turno), g in d.groupby(["amostra", "turno"]):
        q = quadro(turno)
        nacional = sum(k[4] for k in q)
        pela_diferenca = (g.manual_bu - g.linhas_habilitou).clip(lower=0)
        r = razao(g.sem_mesario, g.manual_log, len(q))
        r["nacional_manual_bu"] = nacional
        r["estimativa_nacional"] = [round(nacional * v) for v in (r["fracao"], *r["ic95"])]
        r["pela_diferenca_com_o_bu"] = razao(pela_diferenca, g.manual_bu, len(q))
        r["diferenca_negativa_secoes"] = int((g.linhas_habilitou > g.manual_bu).sum())
        r["secoes_manual_igual_ao_bu"] = int((g.manual_log == g.manual_bu).sum())
        r["secoes_votos_iguais_ao_bu"] = int((g.votos_log == g.comparecimento).sum())
        for c in ("digital_nova", "digital_repetida", "sem_mensagem", "sem_registro_previo"):
            r[c] = int(g[c].sum())
        sem = g.manual_log.ge(10) & g.com_mesario.eq(0)
        r["secoes_com_10_ou_mais_e_nenhuma_identificada"] = int(sem.sum())
        r["secoes_sem_nenhuma_falha_de_identificacao"] = int(g.sem_mesario.eq(0).sum())
        # each "new" finger matched no registered one and no unknown one stored before it
        muitas = g.digital_nova.ge(5)
        r["secoes_com_5_ou_mais_digitais_novas"] = int(muitas.sum())
        r["sem_mesario_nessas_secoes"] = int(g.sem_mesario[muitas].sum())
        r["secoes_sorteadas_sem_log"] = (N_ORIGINAL if nome == "original" else N_AMPLIADA) - len(g)
        por = {}
        for c in ("modelo_urna", "mesarios_registrados", "urnas_com_voto", "uf"):
            por[c] = {str(v): razao(h.sem_mesario, h.manual_log, len(q))
                      for v, h in g.groupby(c) if len(h) > 1 and h.manual_log.sum() > 0}
        r["por"] = por
        res[f"{nome}_{turno}"] = r
    res["associacoes_ampliada"] = associacoes(d[d.amostra == "ampliada"])
    a.saida.mkdir(parents=True, exist_ok=True)
    ordem = ["amostra", "turno", *CHAVE]
    d.sort_values(ordem).to_parquet(a.saida / "secoes_amostra.parquet", index=False,
                                    compression="zstd")
    (a.saida / "resumo.json").write_text(json.dumps(res, indent=1, ensure_ascii=False) + "\n")
    for k, r in res.items():
        if k != "associacoes_ampliada":
            print(k, f"{100 * r['fracao']:.2f}%", [round(100 * v, 2) for v in r["ic95"]],
                  r["estimativa_nacional"])


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("coletar")
    c.add_argument("--amostra", choices=("original", "ampliada"), required=True)
    c.add_argument("--trava", type=Path)
    c.set_defaults(f=cmd_coletar)
    r = sub.add_parser("resumir")
    r.add_argument("--saida", type=Path, default=SAIDA)
    r.set_defaults(f=cmd_resumir)
    for s in (c, r):
        s.add_argument("--parcial", type=Path, default=SAIDA / "parcial")
    a = p.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()
