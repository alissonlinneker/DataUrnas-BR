"""Collectors that stop, resume or meet a failing server lose nothing and hide nothing.

Interrupted writes, late files, dropped connections and partial collections, with
fake data and a local HTTP server. No network access.
"""

from __future__ import annotations

import argparse
import asyncio
import fcntl
import hashlib
import importlib.util
import json
import os
import sys
import threading
import time
import zipfile
from concurrent.futures import ThreadPoolExecutor
from concurrent.futures.process import BrokenProcessPool
from pathlib import Path

import pytest

pytest.importorskip("cryptography")
duckdb = pytest.importorskip("duckdb")

RAIZ = Path(__file__).resolve().parents[2]
SECAO = {"uf": "ac", "cd_mun": "01000", "zona": "0001", "secao": "0001"}
CHAVE = "ac/01000/0001/0001"
FUTURO = "20991231235959"   # a batch written by a machine with a later local time


def _carregar(nome: str, pasta: str = "ele2026"):
    p = RAIZ / "scripts" / pasta / f"{nome}.py"
    spec = importlib.util.spec_from_file_location(f"retomada_{pasta}_{nome}", p)
    mod = importlib.util.module_from_spec(spec)
    caminho = sys.path[:]
    spec.loader.exec_module(mod)
    sys.path[:] = caminho   # some scripts put their folder first: other tests must not see it
    return mod


@pytest.fixture
def sem_espera(monkeypatch) -> list[float]:
    """Replaces time.sleep and records the waits asked for."""
    esperas: list[float] = []
    monkeypatch.setattr(time, "sleep", esperas.append)
    return esperas


# --- JSONL files cut by an interrupted write ---------------------------------

def test_linha_cortada_nao_impede_a_leitura_nem_leva_o_proximo_registro(tmp_path):
    M = _carregar("coleta_comum")
    p = tmp_path / "x.jsonl"
    assert list(M.ler_jsonl(p)) == []
    M.fechar_linha_cortada(p)
    assert not p.exists()
    p.write_bytes('{"a": 1}\n\n{"b": "seção"}'.encode()[:-4])   # cut inside a character
    M.fechar_linha_cortada(p)
    with p.open("a", encoding="utf-8") as fh:
        fh.write('{"c": 3}\n')
    M.fechar_linha_cortada(p)   # a complete file is left as it is
    assert list(M.ler_jsonl(p)) == [{"a": 1}, {"c": 3}] and p.read_bytes().endswith(b'3}\n')


def test_verificar_jws_e_ocorrencias_leem_arquivo_cortado(tmp_path):
    J = _carregar("verificar_jws")
    (tmp_path / "indice.jsonl").write_text('{"sha256": "a", "abr": "br", "idg": 7}\n{"sha2')
    assert J.carregar_totais([str(tmp_path)])[0] == {"a": ("br", "7")}
    R = _carregar("registrar_ocorrencias_publicacao")
    saida = tmp_path / "ocorrencias.jsonl"
    saida.write_text('{"uf": "ac"')
    R.caminhos = lambda turno: {"logs": [], "saida": saida, "base_url": "", "pleito": "3221"}
    assert R.atualizar(2) == 0


@pytest.mark.parametrize(("pasta", "nome"), [("ele2026", "fetch_integridade"),
                                             ("ele2026", "fetch_rdv"),
                                             ("ele2022", "fetch_integridade")])
def test_registro_da_execucao_depois_de_uma_linha_cortada(tmp_path, pasta, nome):
    M = _carregar(nome, pasta)
    p = tmp_path / "execucoes.jsonl"
    p.write_text('{"inicio": "a"}\n{"ini')
    M.registrar_execucao(tmp_path, {"inicio": "b"})
    assert [r["inicio"] for r in M.ler_jsonl(p)] == ["a", "b"]


# --- the newest batch wins the consolidation ---------------------------------

@pytest.mark.parametrize(("pasta", "nome", "partes"), [
    ("ele2026", "fetch_secoes", "secoes_parts"), ("ele2026", "fetch_integridade", "parts"),
    ("ele2022", "fetch_integridade", "parts")])
def test_lote_novo_vence_o_de_relogio_adiantado(tmp_path, pasta, nome, partes):
    M = _carregar(nome, pasta)
    (tmp_path / partes).mkdir()
    (tmp_path / partes / f"secoes-{FUTURO}-1-00001.parquet").touch()
    assert M.Writer(tmp_path, 1).prefix > f"{FUTURO}-1"


def test_fetch_secoes_linha_definitiva_vence_a_provisoria(tmp_path):
    M = _carregar("fetch_secoes")
    velho = M.Writer(tmp_path, 1)
    velho.prefix = f"{FUTURO}-1"
    velho.add(CHAVE, {**SECAO, "status": "sem_bu"}, [])
    M.Writer(tmp_path, 1).add(CHAVE, {**SECAO, "status": "ok"}, [])
    assert M.consolidar(tmp_path, ["ac"]) is True


@pytest.mark.parametrize(("nome", "partes", "tabela", "campo"), [
    ("fetch_secoes", "secoes_parts", "secoes_2026.parquet", "status"),
    ("fetch_integridade", "parts", "secoes.parquet", "status_secao"),
    ("fetch_rdv", "parts", "log_tempo_secoes.parquet", "status")])
def test_uma_uf_nao_apaga_a_tabela_nacional(tmp_path, nome, partes, tabela, campo):
    M = _carregar(nome)
    (tmp_path / partes).mkdir()
    con = duckdb.connect()
    con.execute(f"COPY (SELECT unnest(['ac', 'sp']) AS uf) TO '{tmp_path / tabela}' (FORMAT PARQUET)")
    con.execute(f"""COPY (SELECT 'ac' AS uf, '01000' AS cd_mun, '0001' AS zona, '0001' AS secao,
                                 'ok' AS {campo}, '1' AS _lote)
                    TO '{tmp_path / partes / "secoes-1-1-1.parquet"}' (FORMAT PARQUET)""")
    con.execute(f"""COPY (SELECT 'ac' AS uf, '01000' AS cd_mun, '0001' AS zona, '0001' AS secao, '1' AS _lote)
                    TO '{tmp_path / partes / "arquivos-1-1-1.parquet"}' (FORMAT PARQUET)""")
    antes = (tmp_path / tabela).read_bytes()
    assert M.consolidar(tmp_path) is False
    assert (tmp_path / tabela).read_bytes() == antes


# --- consolidation: exit code and concurrent processes -----------------------

class _FetcherListaPronta:
    """Lists one section, already in the checkpoint."""
    stats: dict = {}

    def __init__(self, **k):
        pass

    def rate_info(self):
        return ""

    async def close(self):
        pass

    async def get_json(self, url):
        return {"abr": [{"cd": "AC", "mu": [{"cd": "01000", "zon": [
            {"cd": "0001", "sec": [{"ns": "0001"}]}]}]}]}


@pytest.mark.parametrize("nome", ["fetch_integridade", "fetch_rdv"])
@pytest.mark.parametrize(("completo", "codigo"), [(False, 2), (True, 0)])
def test_consolidacao_incompleta_muda_o_codigo_de_saida(tmp_path, monkeypatch, nome, completo,
                                                        codigo):
    M = _carregar(nome)
    monkeypatch.setattr(M.E, "HttpFetcher", _FetcherListaPronta)
    (tmp_path / "checkpoint.txt").write_text(CHAVE + "\n")
    args = M.parse_args(["--turno", "2", "--ufs", "ac", "--workers", "1",
                         "--saida", str(tmp_path)])
    exigidas = []

    def consolidar(*a):
        exigidas.append(a[-1])
        return completo

    monkeypatch.setattr(M, "consolidar", consolidar)
    assert asyncio.run(M.run(args)) == codigo
    assert exigidas == [["ac"]]   # one process per UF does not answer for the others


def test_integridade_consolidada_responde_pelas_ufs_pedidas(tmp_path):
    M = _carregar("fetch_integridade")
    vazio = {"n_arquivos": 0, "n_hash_confere": 0, "n_hash_diverge": 0, "n_sem_hash": 0,
             "n_indisponiveis": 0}
    M.Writer(tmp_path, 1).add(CHAVE, {**SECAO, **vazio, "status_secao": "nao_instalada"}, [])
    (tmp_path / "erros-1.txt").write_text("sp/1/1/1:HTTP 503\n")
    aud = tmp_path / "auditoria"
    assert M.consolidar(tmp_path, aud, 1, ["ac"]) is True
    assert M.consolidar(tmp_path, aud, 1, ["ac", "sp"]) is False
    assert M.consolidar(tmp_path, aud) is False


def test_consolidacao_espera_a_de_outro_processo(tmp_path):
    M = _carregar("coleta_comum")
    dentro, maximo = [], []

    @M.um_por_vez
    def consolidar(out, x, y=0):
        dentro.append(x)
        maximo.append(len(dentro))
        time.sleep(0.05)
        dentro.pop()
        return x + y

    # each call opens the folder again, so the lock also holds between threads
    with ThreadPoolExecutor(4) as ex:
        assert list(ex.map(lambda x: consolidar(tmp_path / "novo", x, y=1), range(4))) == [1, 2, 3, 4]
    assert maximo == [1, 1, 1, 1] and not list((tmp_path / "novo").iterdir())


@pytest.mark.parametrize(("pasta", "nome"), [("ele2026", "fetch_secoes"),
                                             ("ele2026", "fetch_integridade"),
                                             ("ele2026", "fetch_rdv"),
                                             ("ele2022", "fetch_integridade")])
def test_todo_coletor_espera_a_consolidacao_em_andamento(tmp_path, pasta, nome):
    M = _carregar(nome, pasta)
    feitas = []
    fd = os.open(tmp_path, os.O_RDONLY)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX)   # another process is consolidating
        t = threading.Thread(target=lambda: feitas.append(M.consolidar(tmp_path)))
        t.start()
        t.join(0.5)
        assert t.is_alive() and not feitas
    finally:
        os.close(fd)
    t.join(60)
    assert len(feitas) == 1 and not feitas[0]   # an empty folder is never complete


# --- a partial collection never replaces a complete one ----------------------

def test_resultado_parcial_nao_substitui_o_completo(tmp_path, monkeypatch):
    M = _carregar("fetch_resultados")
    faltam = {"ac01007"}

    class F(_FetcherListaPronta):
        async def get_json(self, url):
            if "/config/" in url:
                return {"abr": [{"cd": uf.upper(), "mu": [
                    {"cd": "01007", "cdi": "1", "nm": "X", "c": "n", "z": []}]}
                    for uf in [*M.ESTADOS, "zz"]]}
            abr = url.rsplit("/", 1)[1].split("-")[0]
            if abr in faltam:
                raise RuntimeError("HTTP 503")
            return {"dg": "d", "hg": "h", "v": {"vv": "10"}, "carg": [{"agr": [{"par": [
                {"cand": [{"n": "13", "vap": "10"}]}]}]}]}

    monkeypatch.setattr(M.E, "HttpFetcher", F)
    nomes = ["candidatos.parquet", "resultado_municipio.parquet", "resultado_uf.parquet",
             "resumo_br.json"]
    for n in nomes:
        (tmp_path / n).write_bytes(b"complete")
    args = M.parse_args(["--saida", str(tmp_path)])
    assert asyncio.run(M.main(args)) == 2
    assert [(p.name, p.read_bytes()) for p in sorted(tmp_path.iterdir())] == [
        (n, b"complete") for n in nomes]
    faltam.clear()
    assert asyncio.run(M.main(args)) == 0
    assert json.loads((tmp_path / "resumo_br.json").read_text())["n_municipios"] == 28


# --- versionar_t2 ------------------------------------------------------------

def test_falha_na_lista_de_municipios_nao_derruba_o_coletor(tmp_path):
    M = _carregar("versionar_t2")
    t = M.Totais(None, tmp_path, M.Alertas(tmp_path / "alertas.jsonl"))
    respostas = [RuntimeError("HTTP 503"), ValueError("invalid JSON"), ["ac01007", "sp71072"]]
    rodadas = []

    async def municipios():
        r = respostas.pop(0)
        if isinstance(r, Exception):
            raise r
        return r

    async def cenario():
        parar = asyncio.Event()

        async def rodada(abrs):
            rodadas.append(abrs)
            if len(rodadas) == 4:
                parar.set()
            return 0

        t.municipios, t.rodada = municipios, rodada
        await asyncio.wait_for(t.loop(["ac"], 0.001, 900, parar), 10)

    asyncio.run(cenario())
    assert rodadas == [["br", "ac"]] * 3 + [["ac01007"]]


class _Tse:
    """aux.json, BU and signature of one section, as the collector sees them."""

    def __init__(self):
        self.arqs = {"x-bu.dat": b"bu"}     # listed in the aux.json
        self.fora: set[str] = set()         # listed, but answering 404
        self.gets: list[str] = []

    async def get(self, url):
        nome = url.rsplit("/", 1)[1]
        self.gets.append(nome)
        if nome.endswith("aux.json"):
            tipos = {"bu.dat": "bu", "vota.vsc": "vota"}
            return json.dumps({"st": "Recebida", "hashes": [{"hash": "aa", "arq": [
                {"tp": tipos[n.split("-")[1]], "nm": n} for n in self.arqs]}]}).encode()
        return None if nome in self.fora else self.arqs.get(nome)

    async def head(self, url):
        nome = url.rsplit("/", 1)[1]
        if nome in self.fora:
            return None
        return {"etag": f'"{hashlib.md5(self.arqs[nome]).hexdigest()}"'}


@pytest.fixture
def coletor(tmp_path, monkeypatch):
    """(module, server, function that opens a collector on the same folder)."""
    M = _carregar("versionar_t2")
    monkeypatch.setattr(M, "votos_bu", lambda raw: (10, [("nominal", 13, 10)]))
    tse = _Tse()
    with ThreadPoolExecutor(1) as pool:
        yield M, tse, lambda: M.Bus(tse, tmp_path, M.Alertas(tmp_path / "alertas.jsonl"),
                                    pool, 1000)


def _alertas(pasta: Path) -> list[str]:
    p = pasta / "alertas.jsonl"
    return [json.loads(ln)["tipo"] for ln in p.read_text().splitlines()] if p.exists() else []


def test_assinatura_publicada_depois_do_bu_e_baixada(coletor):
    _, tse, abrir = coletor
    b = abrir()

    def ciclo():
        asyncio.run(b.secao(SECAO))
        return CHAVE in b.sem_vsc, b._tem_vsc(CHAVE, "aa")

    assert ciclo() == (True, False)             # the BU came without any signature listed
    tse.arqs["x-vota.vsc"] = b"vsc"
    tse.fora = {"x-vota.vsc"}
    assert ciclo() == (True, False)             # listed, but the file is not there yet
    b.flush()
    b = abrir()                                 # restarting does not forget it
    tse.fora = set()
    assert ciclo() == (False, True)
    assert tse.gets.count("x-bu.dat") == 1


def test_assinatura_e_procurada_em_cada_pacote(coletor):
    M, _, abrir = coletor
    b = abrir()
    for r in ({"t": "bu", "k": CHAVE, "hash": "aa"}, {"t": "bu", "k": CHAVE, "hash": "bb"},
              {"t": "arq", "k": CHAVE, "hash": "aa", "nome": "x-vota.vsc", "tipo": "vota",
               "md5": "0"}):
        b.estado.gravar(r)
    b.estado.flush()
    assert abrir().sem_vsc == {CHAVE}           # package bb still has no signature


def test_estado_cortado_nao_impede_o_reinicio(coletor, tmp_path):
    M, _, abrir = coletor
    b = abrir()
    asyncio.run(b.secao(SECAO))
    b.flush()
    estado = tmp_path / "bus" / "estado.jsonl"
    completo = estado.read_bytes()
    estado.write_bytes(completo[:-10])          # killed in the middle of the last record
    (tmp_path / "totais").mkdir()
    (tmp_path / "totais" / "indice.jsonl").write_text('{"abr": "br", "sha256": "x"}\n{"ab')
    b = abrir()
    assert set(b.estado.bus) == {CHAVE} and b.estado.aux == {}
    assert set(M.Totais(None, tmp_path, None).ultimo) == {"br"}
    asyncio.run(b.secao(SECAO))
    b.flush()
    assert abrir().estado.aux.keys() == {CHAVE}   # the new record did not join the cut one


def test_arquivo_removido_gera_um_alerta_por_remocao(coletor, tmp_path):
    _, tse, abrir = coletor
    b = abrir()
    asyncio.run(b.secao(SECAO))
    tse.fora = {"x-bu.dat"}
    for _ in range(3):
        asyncio.run(b.conferir(CHAVE, SECAO))
    b.flush()
    b = abrir()
    asyncio.run(b.conferir(CHAVE, SECAO))
    assert _alertas(tmp_path) == ["arquivo_removido"]
    for fora in (set(), {"x-bu.dat"}):          # back on the server, then removed again
        tse.fora = fora
        asyncio.run(b.conferir(CHAVE, SECAO))
    assert _alertas(tmp_path) == ["arquivo_removido"] * 2


def test_arquivo_alterado_e_indisponivel_gera_um_alerta(coletor, tmp_path):
    _, tse, abrir = coletor
    b = abrir()
    asyncio.run(b.secao(SECAO))

    async def head(url):
        return {"etag": '"outro"'}

    tse.head, tse.fora = head, {"x-bu.dat"}
    for _ in range(3):
        asyncio.run(b.conferir(CHAVE, SECAO))
    assert _alertas(tmp_path) == ["arquivo_alterado_indisponivel"]


def test_bu_ilegivel_e_guardado_e_alertado_uma_vez(coletor, tmp_path, monkeypatch):
    M, tse, abrir = coletor
    b = abrir()

    def ilegivel(raw):
        raise ValueError("not a BU")

    def pool_quebrado(raw):
        raise BrokenProcessPool("worker killed")

    monkeypatch.setattr(M, "votos_bu", pool_quebrado)
    with pytest.raises(BrokenProcessPool):      # says nothing about the BU: tried again
        asyncio.run(b.secao(SECAO))
    assert not _alertas(tmp_path) and not b.estado.bus.get(CHAVE)
    monkeypatch.setattr(M, "votos_bu", ilegivel)
    tse.gets.clear()
    for _ in range(3):
        asyncio.run(b.secao(SECAO))
    assert tse.gets.count("x-bu.dat") == 1 and _alertas(tmp_path) == ["bu_ilegivel"]
    b.flush()
    assert abrir().estado.bus[CHAVE]["aa"]["votos"] is None
    # the same address now has another unreadable content: reported, not lost
    tse.arqs["x-bu.dat"] = b"outro"
    asyncio.run(b.conferir(CHAVE, SECAO))
    assert _alertas(tmp_path) == ["bu_ilegivel", "arquivo_alterado"]


def test_lista_de_secoes_invalida_usa_a_ultima_boa(coletor):
    _, tse, abrir = coletor
    b = abrir()
    respostas = [b'{"abr": []}', b"<html>", None]

    async def get(url):
        return respostas.pop(0)

    tse.get = get
    assert [asyncio.run(b.lista_secoes("ac")) for _ in range(3)] == [{"abr": []}] * 3


# --- dropped connections and refusals ----------------------------------------

def _leituras(servidor):
    C, Z = _carregar("conferir_acervo_bu"), _carregar("zeresima")
    P, A = _carregar("confronto_pacote_t2"), _carregar("comparar_pacotes_arquivados")
    u = servidor.url
    return {"acervo": lambda: C.baixar_range(u, 0, 99),
            "zeresima": lambda: Z.baixar_range(u, 0, 100, len(servidor.corpo)),
            "pacote": lambda: P.HttpRangeFile(u).read(100),
            "arquivados": lambda: A.fetch(u, "0-99")[0]}


@pytest.mark.parametrize("leitor", ["acervo", "zeresima", "pacote", "arquivados"])
@pytest.mark.parametrize("falha", ["cortar_em", "falhar_em"])
def test_leitura_por_faixa_espera_e_repete(servidor, sem_espera, leitor, falha):
    ler = _leituras(servidor)[leitor]
    setattr(servidor, falha, {("GET", 1), ("GET", 2)})
    assert ler() == servidor.corpo[:100] and servidor.n["GET"] == 3
    assert len(sem_espera) == 2 and min(sem_espera) >= 5   # never asked again at once


def test_pacote_repete_o_head(servidor, sem_espera):
    P = _carregar("confronto_pacote_t2")
    servidor.falhar_em = {("HEAD", 1)}
    assert P.HttpRangeFile(servidor.url).size == len(servidor.corpo) and sem_espera


# --- open data zips ----------------------------------------------------------

def test_zip_cortado_e_baixado_de_novo(servidor, sem_espera, tmp_path):
    M = _carregar("confronto_dados_abertos")
    servidor.cortar_em = {("GET", 1)}
    st, sha = M._get(servidor.url, M.Ritmo(0), tmp_path / "x.zip")
    assert (st, sha) == (200, hashlib.sha512(servidor.corpo).hexdigest())
    assert (tmp_path / "x.zip").read_bytes() == servidor.corpo and servidor.n["GET"] == 2


def test_zip_com_sha512_diferente_fica_pendente(tmp_path, monkeypatch):
    M = _carregar("confronto_dados_abertos")
    url = "https://cdn/votacao_secao_2026_BR.zip"
    corpo, sha_st = b"velho", 200
    baixados = []

    def _get(u, ritmo, destino=None, tentativas=5):
        if u.startswith(M.CKAN):
            return 200, json.dumps({"result": {"resources": [{"name": "x", "url": url}]}})
        if u.endswith(".sha512"):
            return sha_st, hashlib.sha512(b"novo").hexdigest().encode() if sha_st == 200 else None
        baixados.append(u)
        destino.write_bytes(corpo)
        return 200, hashlib.sha512(corpo).hexdigest()

    monkeypatch.setattr(M, "_get", _get)
    a = argparse.Namespace(brutos=str(tmp_path), intervalo=0)

    def rodar() -> dict:
        saiu_com_erro = False
        try:
            M.cmd_baixar(a)
        except SystemExit:
            saiu_com_erro = True
        r = M._ler_manifesto(tmp_path / "manifesto.jsonl")[url]
        assert saiu_com_erro is not r["ok"]
        return r

    assert rodar()["ok"] is False and not list(tmp_path.glob("*.zip"))   # "extrair" cannot read it
    with (tmp_path / "manifesto.jsonl").open("a") as fh:
        fh.write('{"url": "cut')
    corpo = b"novo"
    assert rodar()["ok"] is True and len(baixados) == 2
    rodar()
    assert len(baixados) == 2                    # only now it is skipped
    # the hash could not be read (not the same as a 404: there may be one)
    (tmp_path / "manifesto.jsonl").unlink()
    sha_st = -1
    assert rodar()["ok"] is False
    sha_st = 404
    assert rodar()["ok"] is True


def test_csv_de_um_zip_anterior_e_extraido_de_novo(tmp_path):
    M = _carregar("confronto_dados_abertos")
    for i, texto in enumerate(("velho", "novo")):
        with zipfile.ZipFile(tmp_path / "bweb.zip", "w") as z:
            z.writestr("x.csv", texto)
        os.utime(tmp_path / "bweb.zip", (2e9 + i, 2e9 + i))
        p, = M._descompactar(tmp_path, tmp_path / "csv", lambda z, m: True)
        assert p.read_text() == texto
        os.utime(p, (2e9 + i, 2e9 + i))


# --- unfinished work is not marked as done -----------------------------------

def test_coerencia_refaz_a_uf_com_download_que_falhou(tmp_path):
    M = _carregar("coerencia_cargos")
    assert not M.ja_extraida(tmp_path, "x")
    (tmp_path / "cargos_x.parquet").touch()
    for erros, pronta in (([], True), ([{"erro": "decode: ValueError()"}], True),
                          ([{"erro": "download: OSError()"}], False)):
        (tmp_path / "erros_x.json").write_text(json.dumps({"erros": erros}))
        assert M.ja_extraida(tmp_path, "x") is pronta


def test_coerencia_nao_troca_a_extracao_por_uma_pior(tmp_path, monkeypatch):
    import pandas as pd

    M = _carregar("coerencia_cargos")
    monkeypatch.setattr(M, "ProcessPoolExecutor", M.ThreadPoolExecutor)
    monkeypatch.setattr(M, "membros", lambda url, sufixo: ([{"nome": "a"}, {"nome": "b"}], None))
    monkeypatch.setattr(M, "baixar_lote", lambda t: None)
    a = argparse.Namespace(saida=str(tmp_path), ufs="ac", ano=2026, turno=2, sa=False,
                           conns=1, workers=1, lote=9)

    def rodada(falhas: int, cargos: int) -> int:
        monkeypatch.setattr(M, "decodificar_lote", lambda t: {
            "cargos": [{"c": 1}] * cargos, "votos": [{"v": 1}], "erros": [{"erro": "download: x"}] * falhas})
        try:
            M.cmd_extrair(a)
        except SystemExit as e:
            assert e.code == 2
        return pd.read_parquet(tmp_path / "cargos_2026_2_ac.parquet").shape[0]

    assert [rodada(1, 5), rodada(2, 0), rodada(0, 6), rodada(2, 0)] == [5, 5, 6, 6]


def test_trava_libera_mesmo_com_erro(tmp_path):
    M = _carregar("coleta_comum")

    @M.um_por_vez
    def falha(out):
        raise ValueError("x")

    for _ in range(2):
        t = threading.Thread(target=lambda: pytest.raises(ValueError, falha, tmp_path))
        t.start()
        t.join(5)
        assert not t.is_alive()
