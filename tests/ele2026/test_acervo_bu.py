"""Archive of signed 2026 BUs: manifest rows and verification (no network).

Uses the real AC 01066/0004/0077 1st round BU and its -vota.vsc fixtures.
"""

from __future__ import annotations

import argparse
import hashlib
import http.server
import importlib.util
import io
import json
import shutil
import subprocess
import sys
import tarfile
import threading
import warnings
import zipfile
import zlib
from pathlib import Path

import pytest

pytest.importorskip("cryptography")

RAIZ = Path(__file__).resolve().parents[2]
FIX = Path(__file__).parent / "fixtures"
BU = (FIX / "bu_ac_m01066_z0004_s0077.bin").read_bytes()
VSC = (FIX / "vsc_ac_m01066_z0004_s0077.bin").read_bytes()
NOME_BU = "o03220ac0106600040077-bu.dat"
NOME_VSC = "o03220ac0106600040077-vota.vsc"


def _carregar():
    p = RAIZ / "scripts" / "ele2026" / "conferir_acervo_bu.py"
    spec = importlib.util.spec_from_file_location("conferir_acervo_bu", p)
    mod = importlib.util.module_from_spec(spec)
    # registered so the process pool of cmd_conferir can pickle its functions
    sys.modules["conferir_acervo_bu"] = mod
    spec.loader.exec_module(mod)
    return mod


C = _carregar()


def _manifesto(asset: str = "acervo_bu_2026_1t_AC.tar") -> dict[str, dict]:
    """Manifest rows as read back from disk (text values)."""
    linhas = C.linhas_secao({NOME_BU: BU, NOME_VSC: VSC})
    for r in linhas:
        r["data_zip"] = "2026-10-04 17:30:00"
        r["asset"] = asset if r["tipo"] == "bu" else None
    return {r["arquivo"]: {k: C._txt(r.get(k)) for k in C.CAMPOS} for r in linhas}


def test_linhas_secao_confere_assinatura():
    bu, vsc = C.linhas_secao({NOME_VSC: VSC, NOME_BU: BU})
    assert (bu["arquivo"], vsc["arquivo"]) == (NOME_BU, NOME_VSC)
    assert (bu["turno"], bu["uf"], bu["cd_mun"], bu["zona"], bu["secao"]) == \
        (1, "AC", "01066", "0004", "0077")
    assert bu["sha512"] == hashlib.sha512(BU).hexdigest()
    assert bu["sha512_assinado"] == bu["sha512"]
    assert bu["hash_confere"] is True and bu["assinatura_arquivo"] is True
    assert bu["par"] == NOME_VSC and vsc["par"] == NOME_BU
    assert vsc["vsc_valida"] is True and vsc["vsc_falhas"] is None
    assert C.secao_ok([bu, vsc])


def test_bu_alterado_nao_confere():
    alterado = BU[:-1] + bytes([BU[-1] ^ 1])
    bu, vsc = C.linhas_secao({NOME_BU: alterado, NOME_VSC: VSC})
    assert bu["hash_confere"] is False
    assert vsc["vsc_valida"] is True    # the signature file itself is intact
    assert not C.secao_ok([bu, vsc])


def test_manifesto_ida_e_volta(tmp_path):
    linhas = list(_manifesto().values())
    p = tmp_path / "m.csv.gz"
    C.escrever_manifesto(p, linhas)
    lido = C.ler_manifesto(p)
    assert lido[NOME_BU]["hash_confere"] == "true"
    assert lido[NOME_VSC]["asset"] == ""
    assert list(lido[NOME_BU]) == C.CAMPOS
    # deterministic output: same rows, same bytes
    p2 = tmp_path / "m2.csv.gz"
    C.escrever_manifesto(p2, list(reversed(linhas)))
    assert p.read_bytes() == p2.read_bytes()


def test_conferir_secao_com_e_sem_assinatura():
    m = _manifesto()
    probs, modo, ok = C.conferir_secao({NOME_BU: BU, NOME_VSC: VSC}, m, None)
    assert (probs, modo, ok) == ([], "assinatura", True)
    probs, modo, ok = C.conferir_secao({NOME_BU: BU}, m, "acervo_bu_2026_1t_AC.tar")
    assert (probs, modo, ok) == ([], "hash", True)
    alterado = BU[:-1] + bytes([BU[-1] ^ 1])
    probs, modo, ok = C.conferir_secao({NOME_BU: alterado}, m, "acervo_bu_2026_1t_AC.tar")
    assert modo == "hash" and not ok
    textos = " ".join(p["problema"] for p in probs)
    assert "sha512" in textos and "signed SHA-512" in textos
    probs, _, _ = C.conferir_secao({NOME_BU: BU}, m, "outro.tar")
    assert probs and "manifest lists it" in probs[0]["problema"]


def _tar(path: Path, arquivos: dict[str, bytes]) -> None:
    with tarfile.open(path, "w", format=tarfile.USTAR_FORMAT) as tf:
        for nome in sorted(arquivos):
            ti = tarfile.TarInfo(nome)
            ti.size = len(arquivos[nome])
            tf.addfile(ti, io.BytesIO(arquivos[nome]))


def test_agrupar_secoes_do_tar(tmp_path):
    outro = "o03220ac0106600040078-bu.dat"
    p = tmp_path / "a.tar"
    _tar(p, {NOME_BU: BU, NOME_VSC: VSC, outro: b"x"})
    secoes = list(C.agrupar_secoes(C.ler_tar(p)))
    assert [sorted(s) for s in secoes] == [[NOME_BU, NOME_VSC], [outro]]


@pytest.mark.skipif(shutil.which("zstd") is None, reason="zstd command line tool not found")
def test_ler_tar_zst(tmp_path):
    # tarfile leaves the record padding unread; ler_tar must still end cleanly
    p = tmp_path / "a.tar"
    _tar(p, {NOME_BU: BU, NOME_VSC: VSC})
    subprocess.run(["zstd", "-q", "--rm", str(p)], check=True)
    itens = dict(C.ler_tar(tmp_path / "a.tar.zst"))
    assert itens == {NOME_BU: BU, NOME_VSC: VSC}


def _somas(d: Path) -> None:
    (d / "SHA512SUMS").write_text("".join(
        f"{C.sha512_arquivo(p)}  {p.name}\n" for p in sorted(d.iterdir())
        if p.name.startswith(("acervo_bu_", "manifesto_bu_", "resumo_bu_"))))


class _Tse:
    """Local HTTP server with one zip, answering HEAD and Range like the TSE CDN."""

    def __init__(self):
        self.publicar({NOME_BU: BU, NOME_VSC: VSC})
        self.gets = 0
        self.trocar_apos = None   # number of GETs after which another zip is served
        dono = self

        class H(http.server.BaseHTTPRequestHandler):
            def _cab(self, status, corpo, **extra):
                self.send_response(status)
                self.send_header("ETag", dono.etag)
                self.send_header("Content-Length", str(len(corpo)))
                for k, v in extra.items():
                    self.send_header(k.replace("_", "-"), v)
                self.end_headers()

            def do_HEAD(self):
                self._cab(200, dono.corpo)

            def do_GET(self):
                dono.gets += 1
                if dono.trocar_apos is not None and dono.gets > dono.trocar_apos:
                    dono.etag = '"outro"'
                if self.headers.get("If-Range") not in (None, dono.etag):
                    self._cab(200, dono.corpo)
                    self.wfile.write(dono.corpo)
                    return
                ini, fim = map(int, self.headers["Range"].removeprefix("bytes=").split("-"))
                parte = dono.corpo[ini:fim + 1]
                self._cab(206, parte,
                          Content_Range=f"bytes {ini}-{ini + len(parte) - 1}/{len(dono.corpo)}")
                self.wfile.write(parte)

            def log_message(self, *a):
                pass

        self.srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H)
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()
        self.url = f"http://127.0.0.1:{self.srv.server_port}/{{t}}{{uf}}.zip"

    def publicar(self, membros) -> None:
        buf = io.BytesIO()
        with warnings.catch_warnings(), zipfile.ZipFile(buf, "w") as z:
            warnings.simplefilter("ignore")   # repeated names are one of the cases
            for nome, raw in membros.items() if isinstance(membros, dict) else membros:
                z.writestr(nome, raw)
        self.corpo = buf.getvalue()
        self.etag = f'"{hashlib.md5(self.corpo).hexdigest()}"'


@pytest.fixture
def tse(monkeypatch):
    s = _Tse()
    monkeypatch.setattr(C, "URL", s.url)
    yield s
    s.srv.shutdown()


@pytest.fixture
def acervo(tmp_path):
    C.escrever_manifesto(tmp_path / "manifesto_bu_2026_1t.csv.gz", list(_manifesto().values()))
    _somas(tmp_path)
    return argparse.Namespace(acervo=str(tmp_path), tse=True, estado=str(tmp_path / "reg"),
                              ufs="AC", turnos="1", workers=1, conexoes=2, saida="")


def _registro(a) -> dict:
    return json.loads((Path(a.estado) / "releitura_1t_AC.json").read_text())


def test_releitura_registra_e_retoma_so_com_o_mesmo_etag(tse, acervo, capsys):
    tse.publicar({NOME_BU: BU, NOME_VSC: VSC, "leiame.pdf": b"x",
                  "o03220ac0106600040077-rdv.dat": b"y"})
    assert C.cmd_conferir(acervo) == 0
    r = _registro(acervo)
    assert (r["esperados"], r["conferidos"], r["problemas"], r["membros_zip"]) == (2, 2, 0, 4)
    assert r["etag"] == tse.etag and r["novos"] == r["ausentes"] == r["diferentes"] == 0
    gets = tse.gets
    assert C.cmd_conferir(acervo) == 0 and tse.gets == gets   # resumed with one HEAD only
    assert '"1t": "1 de 28"' in capsys.readouterr().out
    # closing the round needs the 28 UFs, even when every UF read so far is clean
    assert C.cmd_conferir(argparse.Namespace(**{**vars(acervo), "ufs": ""})) == 1
    # another version of the zip is read again; an empty record is never accepted
    tse.publicar({NOME_BU: BU, NOME_VSC: VSC, "leiame.pdf": b"xx"})
    assert C.cmd_conferir(acervo) == 0 and tse.gets > gets
    (Path(acervo.estado) / "releitura_1t_AC.json").write_text(
        json.dumps({**r, "etag": tse.etag, "esperados": 0, "conferidos": 0}))
    gets = tse.gets
    assert C.cmd_conferir(acervo) == 0 and tse.gets > gets


def test_identificador_so_e_aceito_se_o_conteudo_for_o_proprio_nome():
    nome = "-ZG1Qx9qy6AK1NkVsuHm2cIPlfhFL0n7K650Yp-buEg=.id"
    certo, outro = _info(nome, zlib.crc32(nome.encode()), 47), _info(nome, 1, 47)
    r = C.nomes_suspeitos([certo], 2, "AM")
    assert r == {"fora_do_padrao": [], "nomes_repetidos": [], "identificadores": [nome]}
    assert C.nomes_suspeitos([outro], 2, "AM")["fora_do_padrao"] == [nome]


_ALTERADO = BU[:-1] + bytes([BU[-1] ^ 1])


@pytest.mark.parametrize(("membros", "campo"), [
    ([(NOME_BU, _ALTERADO), (NOME_VSC, VSC)], "diferentes"),
    ([(NOME_BU, BU)], "ausentes"),
    ([(NOME_BU, BU), (NOME_VSC, VSC), ("o03220ac0106600040078-bu.dat", BU)], "novos"),
    ([(NOME_BU, BU), (NOME_VSC, VSC), ("sub/" + NOME_BU, BU)], "fora_do_padrao"),
    ([(NOME_BU, BU), (NOME_VSC, VSC), ("o03220ac0106600040077-bu2.dat", BU)], "fora_do_padrao"),
    ([(NOME_BU, BU), (NOME_VSC, VSC), ("o03221ac0106600040077-bu.dat", BU)], "fora_do_padrao"),
    ([(NOME_BU, BU), (NOME_BU, BU), (NOME_VSC, VSC)], None),
])
def test_releitura_acusa_cada_diferenca(tse, acervo, membros, campo):
    tse.publicar(membros)
    assert C.cmd_conferir(acervo) == 1
    r = _registro(acervo)
    assert r["problemas"] >= 1
    assert r[campo] == 1 if campo else "repeated" in r["erro"]
    assert C.cmd_conferir(acervo) == 1   # a record with problems is not reused


@pytest.mark.parametrize("n", [1, 2])
def test_releitura_para_se_o_zip_mudar(tse, acervo, n):
    tse.trocar_apos = n
    assert C.cmd_conferir(acervo) == 1
    assert "ArquivoMudou" in _registro(acervo)["erro"]


def test_confrontar_exige_todos_os_pares_e_nenhum_nome_estranho(tse, acervo, monkeypatch):
    d = Path(acervo.acervo)
    a = argparse.Namespace(acervo=str(d), saida="", baixar=False)
    (d / "resumo_bu_2026_1t.json").write_text(json.dumps(
        {"fontes": [{"turno": 1, "uf": "AC", "etag": tse.etag}]}))
    _somas(d)
    assert C.cmd_confrontar(a) == 1   # 55 of the 56 pairs have no manifest rows
    monkeypatch.setattr(C, "pares_pedidos", lambda *_: {(1, "AC")})
    assert C.cmd_confrontar(a) == 0
    tse.publicar({NOME_BU: BU, NOME_VSC: VSC, "sub/" + NOME_BU: BU})
    (d / "resumo_bu_2026_1t.json").write_text(json.dumps(
        {"fontes": [{"turno": 1, "uf": "AC", "etag": tse.etag}]}))
    _somas(d)
    assert C.cmd_confrontar(a) == 1


def test_cmd_conferir_acervo(tmp_path):
    asset = "acervo_bu_2026_1t_AC.tar"
    _tar(tmp_path / asset, {NOME_BU: BU})
    C.escrever_manifesto(tmp_path / "manifesto_bu_2026_1t.csv.gz", list(_manifesto().values()))
    _somas(tmp_path)
    a = argparse.Namespace(acervo=str(tmp_path), tse=False, ufs=" ac", turnos="1", workers=1,
                           saida=str(tmp_path / "prob.csv"))
    assert C.cmd_conferir(a) == 0
    # a selection the manifest does not cover is a failure, never a check of nothing
    for ufs, turnos in (("RR", "1"), ("AC", "2"), ("AC, RR", "1"), ("", "1")):
        assert C.cmd_conferir(argparse.Namespace(**{**vars(a), "ufs": ufs,
                                                    "turnos": turnos})) == 1
    for ufs, turnos in (("XX", "1"), ("AC,", "1"), ("AC", "3")):
        with pytest.raises(SystemExit, match="unknown UF or round"):
            C.cmd_conferir(argparse.Namespace(**{**vars(a), "ufs": ufs, "turnos": turnos}))
    (tmp_path / "SHA512SUMS").rename(tmp_path / "x")
    assert C.cmd_conferir(a) == 1
    (tmp_path / "x").rename(tmp_path / "SHA512SUMS")
    alterado = BU[:-1] + bytes([BU[-1] ^ 1])
    _tar(tmp_path / asset, {NOME_BU: alterado})
    assert C.cmd_conferir(a) == 1
    texto = (tmp_path / "prob.csv").read_text()
    assert "differs from SHA512SUMS" in texto and NOME_BU in texto


def _info(nome: str, crc: int, tamanho: int, offset: int = 0) -> zipfile.ZipInfo:
    i = zipfile.ZipInfo(nome, date_time=(2026, 10, 4, 17, 30, 0))
    i.CRC, i.file_size, i.compress_size, i.header_offset = crc, tamanho, tamanho, offset
    return i


def test_confrontar_membros_classes():
    m = _manifesto()
    crc_bu = int(m[NOME_BU]["crc32"], 16)
    infos = [_info(NOME_BU, crc_bu, len(BU)),
             _info(NOME_VSC, 0, len(VSC)),
             _info("o03220ac0106600040078-bu.dat", 1, 10)]
    classes = {r["arquivo"]: r["classe"] for r in C.confrontar_membros(infos[:2] + infos[2:], m)}
    assert classes == {NOME_BU: "igual", NOME_VSC: "diferente",
                       "o03220ac0106600040078-bu.dat": "novo"}
    classes = {r["arquivo"]: r["classe"] for r in C.confrontar_membros(infos[:1], m)}
    assert classes[NOME_VSC] == "ausente"


def test_planejar_junta_vizinhos():
    infos = [_info("a", 0, 100, 0), _info("b", 0, 100, 2000), _info("c", 0, 100, 10 << 20)]
    plano = C.planejar(infos, chunk=8 << 20, gap=256 << 10)
    assert [[i.filename for i in ms] for _, _, ms in plano] == [["a", "b"], ["c"]]
