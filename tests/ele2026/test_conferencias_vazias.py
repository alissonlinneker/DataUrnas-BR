"""A check that compared nothing, missed a UF or hit an error never ends as a success.

One small case per script: reconcile, publicar_catalogo, versionar_t2,
fetch_secoes, fetch_integridade, pacote_nacional and comparar_pacotes_arquivados.
No network access.
"""

from __future__ import annotations

import argparse
import asyncio
import gzip
import importlib.util
import json
from pathlib import Path

import pytest

duckdb = pytest.importorskip("duckdb")

RAIZ = Path(__file__).resolve().parents[2]
SECAO = {"uf": "ac", "cd_mun": "01000", "zona": "0001", "secao": "0001"}
CHAVE = "ac/01000/0001/0001"


def _carregar(nome: str):
    p = RAIZ / "scripts" / "ele2026" / f"{nome}.py"
    spec = importlib.util.spec_from_file_location(nome, p)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# --- reconcile ---------------------------------------------------------------

def _base(d: Path, nas_secoes: list[str], no_resultado: list[str]) -> str:
    d.mkdir()
    con = duckdb.connect()
    con.sql("create table s(uf varchar, status varchar, comparecimento int, votos_brancos int,"
            " votos_nulos int, votos_nominais int)")
    con.sql("create table v(uf varchar, numero int, votos int, tipo_voto varchar)")
    con.sql("create table r(uf varchar, comparecimento int, votos_brancos int, votos_nulos int,"
            " votos_nulos_tecnicos int, votos_nominais int, secoes_instaladas int, v_13 int)")
    con.sql("create table c as select 13 numero, 1 votos")
    for uf in nas_secoes:
        con.execute("insert into s values (?, 'ok', 10, 0, 0, 10)", [uf])
        con.execute("insert into v values (?, 13, 10, 'nominal')", [uf])
    for uf in no_resultado:
        con.execute("insert into r values (?, 10, 0, 0, 0, 10, 1, 10)", [uf])
    for t, nome in (("s", "secoes_2026"), ("v", "votos_presidente_2026"), ("r", "resultado_uf"),
                    ("c", "candidatos")):
        con.sql(f"copy {t} to '{d / nome}.parquet'")
    return str(d)


def test_reconcile_exige_a_uf_dos_dois_lados(tmp_path):
    M = _carregar("reconcile")
    todas = sorted(M.ESTADOS + ["zz"])
    completa = _base(tmp_path / "a", todas, todas)
    assert M.main(["--base", completa]) == 0
    assert M.main(["--base", completa, "--ufs", "xx"]) == 1
    sem_sp = [u for u in todas if u != "sp"]
    assert M.main(["--base", _base(tmp_path / "b", todas, sem_sp)]) == 1
    assert M.main(["--base", _base(tmp_path / "c", sem_sp, todas)]) == 1
    assert M.main(["--base", _base(tmp_path / "d", sem_sp, sem_sp)]) == 1
    assert M.main(["--base", _base(tmp_path / "e", [], todas)]) == 1


# --- publicar_catalogo -------------------------------------------------------

def test_publicar_catalogo_nao_manda_o_2t_para_a_versao_do_1t(tmp_path, capsys):
    M = _carregar("publicar_catalogo")
    pasta = tmp_path / "p"
    pasta.mkdir()
    args = ["--pasta", str(pasta), "--dist", str(tmp_path / "d")]
    for uf in M.ESTADOS:
        duckdb.sql(f"copy (select 1 a) to '{pasta}/arquivos_{uf}.parquet'")
    for extra in (["--turno", "2"], ["--turno", "2", "--versao", M.VERSAO],
                  ["--turno", "2", "--versao", "v9"]):   # the last one: zz is missing
        with pytest.raises(SystemExit) as e:
            M.main(args + extra)
        assert e.value.code == 2
    duckdb.sql(f"copy (select 1 a) to '{pasta}/arquivos_zz.parquet'")
    capsys.readouterr()
    assert M.main(args + ["--turno", "2", "--versao", "v9"]) == 0
    saida = capsys.readouterr().out
    assert "gh release upload v9 " in saida and "--clobber" not in saida


# --- versionar_t2 ------------------------------------------------------------

def test_regressoes_acusa_candidato_e_campo_que_somem():
    M = _carregar("versionar_t2")
    ant = {"st": 5, "tv": 10, "cand": {"13": 5, "22": 5}}
    assert M.regressoes(ant, {"st": 5, "tv": 10, "cand": {"13": 5}}) == ["candidato 22: 5 -> None"]
    assert M.regressoes(ant, {**ant, "st": None}) == ["st: 5 -> None"]
    assert M.regressoes(ant, ant) == []


def test_totais_guarda_dois_corpos_da_mesma_idg(tmp_path):
    M = _carregar("versionar_t2")
    corpos = [json.dumps({"dg": "25/10/2026", "hg": "20:00:00", "idg": "7", "x": x}).encode()
              for x in (1, 2)]

    class F:
        fila = list(corpos)

        async def get(self, url):
            return self.fila.pop(0)

    t = M.Totais(F(), tmp_path, M.Alertas(tmp_path / "alertas.jsonl"))

    async def dois():
        return [await t.coletar("br"), await t.coletar("br")]

    assert asyncio.run(dois()) == [True, True]
    guardados = sorted((tmp_path / "totais" / "br").iterdir())
    assert sorted(gzip.decompress(p.read_bytes()) for p in guardados) == corpos
    assert (tmp_path / "totais" / "br" / "25102026_200000_7.json.gz") in guardados
    assert "totais_mesma_idg_outro_corpo" in (tmp_path / "alertas.jsonl").read_text()


@pytest.mark.parametrize("corte", [0, 25])
def test_totais_regrava_arquivo_cortado(tmp_path, corte):
    M = _carregar("versionar_t2")
    corpo = json.dumps({"dg": "25/10/2026", "hg": "20:00:00", "idg": "7"}).encode()

    class F:
        async def get(self, url):
            return corpo

    p = tmp_path / "totais" / "br" / "25102026_200000_7.json.gz"
    p.parent.mkdir(parents=True)
    p.write_bytes(gzip.compress(corpo)[:corte])   # what an interrupted write leaves
    t = M.Totais(F(), tmp_path, M.Alertas(tmp_path / "alertas.jsonl"))
    assert asyncio.run(t.rodada(["br"])) == 1
    assert gzip.decompress(p.read_bytes()) == corpo and list(p.parent.iterdir()) == [p]
    assert t.indice.exists() and not (tmp_path / "alertas.jsonl").exists()


def test_totais_interrompido_nao_deixa_arquivo_cortado(tmp_path, monkeypatch):
    M = _carregar("versionar_t2")

    class F:
        async def get(self, url):
            return b'{"dg": "25/10/2026", "hg": "20:00:00", "idg": "7"}'

    def disco_cheio(self, dados):
        with open(self, "wb") as fh:
            fh.write(dados[:25])
        raise OSError("No space left on device")

    t = M.Totais(F(), tmp_path, M.Alertas(tmp_path / "alertas.jsonl"))
    with monkeypatch.context() as m:
        m.setattr(Path, "write_bytes", disco_cheio)
        assert asyncio.run(t.rodada(["br"])) == 0
    assert not list((tmp_path / "totais" / "br").glob("*.json.gz")) and not t.indice.exists()


@pytest.mark.parametrize(("etag", "cont", "alerta"), [
    ('"novo"', {"conferidos": 1, "alterados": 0}, "arquivo_alterado_indisponivel"),
    ('"abc-2"', {"conferidos": 0, "alterados": 0, "sem_md5": 1}, None),
    (None, {"conferidos": 0, "alterados": 0, "sem_md5": 1}, None),
    ('"velho"', {"conferidos": 1, "alterados": 0}, None),
])
def test_conferir_por_etag(tmp_path, etag, cont, alerta):
    M = _carregar("versionar_t2")

    class F:
        async def head(self, url):
            return {"etag": etag}

        async def get(self, url):
            return None   # 404

    b = M.Bus.__new__(M.Bus)
    b.f, b.alertas = F(), M.Alertas(tmp_path / "a.jsonl")
    b.cont, b.pend_estado = {"conferidos": 0, "alterados": 0}, []
    b.estado = argparse.Namespace(arqs={CHAVE: {("h", "n"): {
        "hash": "h", "nome": "n", "md5": "velho", "tipo": "bu"}}})
    asyncio.run(b.conferir(CHAVE, SECAO))
    assert b.cont == cont
    if alerta:
        assert alerta in (tmp_path / "a.jsonl").read_text()
    else:
        assert not (tmp_path / "a.jsonl").exists()


# --- fetch_secoes and fetch_integridade --------------------------------------

@pytest.mark.parametrize(("status", "no_checkpoint"), [("sem_aux", set()), ("sem_bu", set()),
                                                       ("nao_instalada", {CHAVE})])
def test_404_passageiro_fica_fora_do_checkpoint(tmp_path, status, no_checkpoint):
    M = _carregar("fetch_secoes")
    w = M.Writer(tmp_path, 1)
    w.add(CHAVE, {**SECAO, "status": status}, [])
    assert w.done_keys() == no_checkpoint
    assert len(list(w.parts.glob("secoes-*.parquet"))) == 1   # the row itself is written
    assert M.consolidar(tmp_path) is False                    # 27 UFs missing


@pytest.mark.parametrize(("status", "codigo"), [("sem_bu", 2), ("nao_instalada", 0)])
def test_fetch_secoes_com_pendencia_de_checkpoint_antigo(tmp_path, monkeypatch, status, codigo):
    """A provisional section already in the checkpoint is not fetched again: still pending."""
    M = _carregar("fetch_secoes")

    class F:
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

    monkeypatch.setattr(M.E, "HttpFetcher", F)
    with monkeypatch.context() as m:
        m.setattr(M, "STATUS_PROVISORIOS", ())   # as the earlier version wrote it
        w = M.Writer(tmp_path, 1)
        w.add(CHAVE, {**SECAO, "status": status}, [])
    args = M.parse_args(["--ufs", "ac", "--workers", "1", "--saida", str(tmp_path)])
    assert asyncio.run(M.run(args)) == codigo   # the other 27 UFs were not asked for


def test_integridade_uf_sem_lista_conta_como_pendente(tmp_path):
    pytest.importorskip("cryptography")
    M = _carregar("fetch_integridade")
    out = tmp_path / "integridade"
    out.mkdir()
    vazio = {"n_arquivos": 0, "n_hash_confere": 0, "n_hash_diverge": 0, "n_sem_hash": 0,
             "n_indisponiveis": 0}
    w = M.Writer(out, 10)
    w.add(CHAVE, {**SECAO, **vazio, "status_secao": "sem_arquivos"}, [])
    outra = {**SECAO, "secao": "0002"}
    w.add("ac/01000/0001/0002", {**outra, **vazio, "status_secao": "nao_instalada"}, [])
    w.flush()
    assert w.done_keys() == {"ac/01000/0001/0002"}
    (out / "erros-1.txt").write_text(f"sp:sem_cs\n{CHAVE}:sem_arquivos (404)\n")
    assert M.consolidar(out, tmp_path / "auditoria") is False
    r = json.loads((out / "resumo.json").read_text())
    assert r["erros_pendentes"] == 2 and "sp" in r["ufs_faltando"] and len(r["ufs_faltando"]) == 27


# --- pacote_nacional ---------------------------------------------------------

BU_SA = {"bu_candidatos": {13: 10, 22: 5}, "bu_brancos": 1, "bu_nulos": 0, "bu_nominais": 15,
         "bu_comparecimento": 16, "bu_aptos": 20, "bu_codigo_ue": 7}
IMG_SA = {"img_blocos_presidente": 1, "img_candidatos": {13: 10, 22: 5}, "img_brancos": 1,
          "img_nulos": 0, "img_nominais": 15, "img_total_apurado": 16, "img_aptos": 20,
          "img_cab_aptos": 20, "img_cab_comparecimento": None, "img_cab_codigo_ue": 7}


def test_imagem_do_sa_sem_votos_nao_confere():
    M = _carregar("pacote_nacional")
    assert M.comparar_sa(IMG_SA, BU_SA) == []   # only header lines may be absent
    vazia = {k: None for k in IMG_SA} | {"img_blocos_presidente": 0}
    assert M.comparar_sa(vazia, BU_SA) == ["sem_bloco_presidente"]
    assert M.comparar_sa({**IMG_SA, "img_candidatos": None}, BU_SA) == ["candidatos"]
    assert M.comparar_sa({**IMG_SA, "img_total_apurado": None}, BU_SA) == ["total_apurado"]
    assert M.comparar_sa({**IMG_SA, "img_cab_aptos": 21}, BU_SA) == ["cab_aptos"]
    # a section with no votes at all matches only when the zeros were printed
    zero = {k: 0 for k in ("bu_brancos", "bu_nulos", "bu_nominais", "bu_comparecimento")}
    img0 = {k: 0 for k in ("img_brancos", "img_nulos", "img_nominais", "img_total_apurado")}
    bu0 = {**BU_SA, **zero, "bu_candidatos": {}}
    assert M.comparar_sa({**IMG_SA, **img0, "img_candidatos": None}, bu0) == []
    assert M.comparar_sa({**IMG_SA, **{k: None for k in img0}, "img_candidatos": None}, bu0)


def test_baixar_nao_mistura_versoes_do_zip(tmp_path, monkeypatch, servidor):
    M = _carregar("pacote_nacional")
    monkeypatch.setattr(M, "URL", servidor.url + "x_{t}_{uf}.zip")
    (tmp_path / "x_1_AC.part").write_bytes(b"old zip")
    (tmp_path / "x_1_AC.velho.part").write_bytes(b"old zip")
    (tmp_path / "x_1_AC.a.part").write_bytes(servidor.corpo[:100])   # same ETag: resumed
    p = M.baixar("AC", 1, tmp_path)
    assert p.read_bytes() == servidor.corpo and [x.name for x in tmp_path.iterdir()] == [p.name]
    servidor.ignora_range = True
    with pytest.raises(RuntimeError, match="changed during the download"):
        M.baixar("RR", 1, tmp_path)


def test_processar_com_job_que_falha_devolve_1(tmp_path, monkeypatch, servidor):
    M = _carregar("pacote_nacional")
    monkeypatch.setattr(M, "URL", servidor.url + "x_{t}_{uf}.zip")
    a = argparse.Namespace(saida=str(tmp_path / "s"), tmp=str(tmp_path / "t"), ufs="AC",
                           turnos="1", por_velocidade=False, downloads=1, workers=1, paralelo=1)
    servidor.publicar({"leiame.pdf": b"x"})   # a zip without any section is a failed job
    assert M.cmd_processar(a) == 1
    assert not list((tmp_path / "s").iterdir()) and not list((tmp_path / "t").iterdir())

    def falha(*a):
        raise OSError("x")

    monkeypatch.setattr(M, "processar_uf", falha)
    assert M.cmd_processar(a) == 1
    monkeypatch.setattr(M, "processar_uf", lambda *a: None)
    assert M.cmd_processar(a) == 0
    with pytest.raises(SystemExit, match="56 UF/round pairs missing"):
        M.cmd_relatorio(argparse.Namespace(saida=str(tmp_path / "s"), repo=str(tmp_path / "r")))


# --- comparar_pacotes_arquivados ---------------------------------------------

def test_pacote_arquivado_vazio_ou_diferente_nao_e_sucesso(tmp_path, monkeypatch, servidor):
    M = _carregar("comparar_pacotes_arquivados")
    monkeypatch.setattr(M, "URL", servidor.url + "{uf}")
    monkeypatch.setattr(M, "ARCHIVE", servidor.url + "{ts}/{uf}")
    args = ["--ufs", "RR", "--out", str(tmp_path / "d.csv")]
    servidor.publicar({"a-bu.dat": b"1"})
    assert M.main(args) == 0
    lidos = iter([{"a-bu.dat": (1, 1)}, {"a-bu.dat": (1, 2)}])
    with monkeypatch.context() as m:
        m.setattr(M, "index", lambda url: next(lidos))
        assert M.main(args) == 1
    servidor.publicar({})
    with pytest.raises(ValueError, match="0 members"):
        M.main(args)
    with pytest.raises(SystemExit):
        M.main(["--ufs", "XX", "--out", str(tmp_path / "d.csv")])
