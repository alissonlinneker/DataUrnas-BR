"""rdv_nacional_t2.py: RDV and BU of the same package, and late files are not lost.

Fake ClickHouse answer and fake RDV files. No network access.
"""

from __future__ import annotations

import argparse
import asyncio
import concurrent.futures
import importlib.util
import io
import json
import sys
from pathlib import Path

import pandas as pd
import pytest

RAIZ = Path(__file__).resolve().parents[2]
SECAO = ("ac", "01000", "0001", "0001")
COLUNAS = ["uf", "cd_mun", "zona", "secao", "hash", "tipo", "nome", "conteudo"]


@pytest.fixture
def M():
    p = RAIZ / "scripts" / "ele2026" / "rdv_nacional_t2.py"
    spec = importlib.util.spec_from_file_location("rdv_nacional_teste", p)
    mod = importlib.util.module_from_spec(spec)
    caminho = sys.path[:]
    spec.loader.exec_module(mod)
    sys.path[:] = caminho
    return mod


def _clickhouse(M, monkeypatch, *linhas) -> list[str]:
    consultas: list[str] = []

    def ch(sql: str) -> bytes:
        consultas.append(sql)
        buf = io.BytesIO()
        pd.DataFrame([(*SECAO, *ln) for ln in linhas], columns=COLUNAS).to_parquet(buf)
        return buf.getvalue()

    monkeypatch.setattr(M, "ch", ch)
    return consultas


def test_cada_pacote_fica_com_o_seu_par(M, monkeypatch):
    consultas = _clickhouse(M, monkeypatch,
                            ("h1", "bu", "a-bu.dat", b"1"), ("h1", "vota", "a-vota.vsc", b"2"),
                            ("h2", "busa", "a-busa.dat", b"3"), ("h2", "sa", "a-sa.vsc", b"4"),
                            # one package with both pairs, in the order that used to mix them
                            ("h3", "bu", "a-bu.dat", b"5"), ("h3", "busa", "a-busa.dat", b"6"),
                            ("h3", "vota", "a-vota.vsc", b"7"), ("h3", "sa", "a-sa.vsc", b"8"),
                            # machine BU without its signature: the other one does not stand in
                            ("h4", "bu", "a-bu.dat", b"9"), ("h4", "sa", "a-sa.vsc", b"0"))
    r = M._conteudos_uf("ac")
    assert "GROUP BY uf, cd_mun, zona, secao, hash, tipo" in consultas[0]
    assert {k[4]: {tp: c for tp, (_, c) in v.items()} for k, v in r.items()} == {
        "h1": {"bu": b"1", "vota": b"2"}, "h2": {"bu": b"3", "vota": b"4"},
        "h3": {"bu": b"5", "vota": b"7"}, "h4": {"bu": b"9"}}
    assert r[(*SECAO, "h2")]["bu"][0] == "a-busa.dat"   # the name says which BU it is


def test_processar_refaz_a_uf_quando_o_rdv_chega(M, monkeypatch, tmp_path):
    """A UF processed before the download ended is done again, once it has new files."""
    _clickhouse(M, monkeypatch, ("h1", "bu", "a-bu.dat", b"1"), ("h1", "vota", "a-vota.vsc", b"2"),
                ("h2", "bu", "b-bu.dat", b"3"), ("h2", "vota", "b-vota.vsc", b"4"))
    feitas = []

    def rdv_um(tarefa):
        r, d, _ = tarefa
        meta = json.loads((Path(d) / "ok.json").read_text())
        feitas.append(r["hash"])
        return {"cargos": [], "secao": {"chave": r["chave"], "hash": r["hash"],
                                        "ausentes": ",".join(meta["ausentes"]) or None,
                                        "lidos": ",".join(sorted(meta["nomes"].values()))}}

    monkeypatch.setattr(M.A, "_rdv_um", rdv_um)
    monkeypatch.setattr(concurrent.futures, "ProcessPoolExecutor",
                        concurrent.futures.ThreadPoolExecutor)
    lista = dict(zip(COLUNAS[:4], SECAO, strict=True)) | {"hash": "h1"}
    pd.DataFrame([lista]).to_parquet(tmp_path / "lista.parquet")
    brutos = tmp_path / "brutos"
    a = argparse.Namespace(saida=str(tmp_path), ufs="", brutos=str(brutos),
                           brutos_amostra=str(tmp_path / "amostra"), workers=1)

    def linha() -> dict:
        M.cmd_processar(a)
        return pd.read_parquet(tmp_path / "uf" / "ac.parquet").iloc[0].to_dict()

    assert linha()["ausentes"] == "rdv"
    r, = M._registros(pd.DataFrame([lista]))
    d = M.A.dir_bruto(brutos, r)
    d.mkdir(parents=True)
    (d / "a-rdv.dat").write_bytes(b"rdv")
    (d / "ok.json").write_text(json.dumps({"nomes": {"rdv": "a-rdv.dat"}, "ausentes": []}))
    assert linha()["lidos"] == "a-bu.dat,a-rdv.dat,a-vota.vsc"
    linha()
    assert feitas == ["h1", "h1"]                       # complete: skipped from now on
    # the list now points to another package of the section
    pd.DataFrame([lista | {"hash": "h2"}]).to_parquet(tmp_path / "lista.parquet")
    assert linha()["lidos"] == "b-bu.dat,b-vota.vsc" and feitas[-1] == "h2"


def test_rdv_que_deu_404_e_pedido_de_novo(M, monkeypatch, tmp_path):
    from dataurnas.downloader import ele2026 as E

    class F:
        stats: dict = {}

        def __init__(self, **k):
            pass

        def rate_info(self):
            return ""

        async def close(self):
            pass

        async def get(self, url):
            pedidos.append(url)
            return b"rdv" if publicado else None

        async def get_json(self, url):
            return None

    monkeypatch.setattr(E, "HttpFetcher", F)
    regs = M._registros(pd.DataFrame([dict(zip(COLUNAS[:5], (*SECAO, "h1"), strict=True))]))
    d = M.A.dir_bruto(tmp_path, regs[0])
    pedidos: list[str] = []
    for publicado, n_pedidos in ((False, 1), (False, 1), (True, 1), (True, 0)):
        pedidos.clear()
        asyncio.run(M._baixar(regs, tmp_path, 1, 1))
        assert (len(pedidos), M.A.baixado(d)) == (n_pedidos, publicado)


def test_ok_json_cortado_conta_como_nao_baixado(M, tmp_path):
    assert M.A.baixado(tmp_path) is False
    for texto, esperado in (('{"nomes": {', False), ('{"ausentes": ["bu"]}', False),
                            ('{"ausentes": []}', True)):
        (tmp_path / "ok.json").write_text(texto)
        assert M.A.baixado(tmp_path) is esperado


def test_refazer_uma_secao_nao_perde_as_prontas(M, monkeypatch, tmp_path):
    """The raw files of the finished sections may be gone: their rows are kept."""
    _clickhouse(M, monkeypatch, ("h1", "bu", "a-bu.dat", b"1"), ("h1", "vota", "a-vota.vsc", b"2"))
    base = dict(zip(COLUNAS[:4], SECAO, strict=True))
    pd.DataFrame([base | {"hash": "h1"}, base | {"secao": "0002", "hash": "h9"}]).to_parquet(
        tmp_path / "lista.parquet")
    (tmp_path / "uf").mkdir()
    chave = "/".join(SECAO)
    pronta = {"chave": chave[:-4] + "0002", "hash": "h9", "ausentes": None, "lidos": "saved"}
    pd.DataFrame([{"chave": chave, "hash": "h1", "ausentes": "rdv", "lidos": "old"}, pronta]).to_parquet(
        tmp_path / "uf" / "ac.parquet")
    pd.DataFrame([{"chave": chave, "cargo": 1, "v": "old"},
                  {"chave": pronta["chave"], "cargo": 1, "v": "saved"}]).to_parquet(
        tmp_path / "uf" / "ac_cargos.parquet")
    monkeypatch.setattr(M.A, "_rdv_um", lambda t: {
        "cargos": [{"chave": t[0]["chave"], "cargo": 1, "v": "new"}],
        "secao": {"chave": t[0]["chave"], "hash": t[0]["hash"], "ausentes": "rdv", "lidos": "new"}})
    monkeypatch.setattr(concurrent.futures, "ProcessPoolExecutor", concurrent.futures.ThreadPoolExecutor)
    M.cmd_processar(argparse.Namespace(saida=str(tmp_path), ufs="", brutos=str(tmp_path / "b"),
                                       brutos_amostra=str(tmp_path / "a"), workers=1))
    assert pd.read_parquet(tmp_path / "uf" / "ac.parquet")["lidos"].tolist() == ["new", "saved"]
    assert pd.read_parquet(tmp_path / "uf" / "ac_cargos.parquet")["v"].tolist() == ["new", "saved"]


def test_arquivo_que_o_tse_deixou_de_servir_continua_no_ok_json(M, monkeypatch, tmp_path):
    from dataurnas.downloader import ele2026 as E

    class F:
        stats: dict = {}

        def __init__(self, **k):
            pass

        def rate_info(self):
            return ""

        async def close(self):
            pass

        async def get(self, url):
            return None

        get_json = get

    monkeypatch.setattr(E, "HttpFetcher", F)
    r = {**dict(zip(COLUNAS[:5], (*SECAO, "h1"), strict=True)), "chave": "/".join(SECAO), "turno": 2}
    monkeypatch.setattr(M.A, "pedidos", lambda a: [r])
    d = M.A.dir_bruto(tmp_path, r)
    d.mkdir(parents=True)
    (d / "a-rdv.dat").write_bytes(b"rdv")
    (d / "ok.json").write_text(json.dumps({"nomes": {"rdv": "a-rdv.dat", "bu": "gone.dat"},
                                           "ausentes": ["vota"]}))
    asyncio.run(M.A._baixar(None, tmp_path, 1))
    meta = json.loads((d / "ok.json").read_text())
    assert meta["nomes"] == {"rdv": "a-rdv.dat"} and sorted(meta["ausentes"]) == ["bu", "vota"]
