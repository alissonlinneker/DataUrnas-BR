"""verificar_jws.py: success only when every signature and every field was checked.

The .jws files are signed here with a test key that takes the place of the
official one. No network access.
"""

from __future__ import annotations

import argparse
import base64
import importlib.util
import json
from pathlib import Path

import pytest

ed25519 = pytest.importorskip("cryptography.hazmat.primitives.asymmetric.ed25519")

RAIZ = Path(__file__).resolve().parents[2]
COLUNAS = ["secoes", "aptos", "comparecimento", "abstencao", "votos_13", "votos_22", "brancos",
           "nulos", "outros"]
SOMA_BU = {"br": [2, 30, 20, 10, 9, 8, 1, 2, 0], "ac": [2, 30, 20, 10, 9, 8, 1, 2, 0]}


def _b64(b: bytes) -> str:
    return base64.urlsafe_b64encode(b).rstrip(b"=").decode()


@pytest.fixture
def J(monkeypatch):
    p = RAIZ / "scripts" / "ele2026" / "verificar_jws.py"
    spec = importlib.util.spec_from_file_location("verificar_jws_teste", p)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.chave_teste = ed25519.Ed25519PrivateKey.generate()
    monkeypatch.setitem(mod.JWK_OFICIAL, "x",
                        _b64(mod.chave_teste.public_key().public_bytes_raw()))
    return mod


def _payload(abr: str) -> dict:
    return {"ele": "6258", "t": "2", "cdabr": abr, "s": {"si": "2"},
            "e": {"esi": "30", "c": "20", "a": "10"}, "v": {"vb": "1", "vn": "2", "vnt": "0"},
            "carg": [{"agr": [{"par": [{"cand": [{"n": "13", "vap": "9"},
                                                {"n": "22", "vap": "8"}]}]}]}]}


@pytest.fixture
def caso(J, tmp_path):
    """Runs verificar and confrontar over one .jws per scope, after a change."""
    def gravar(abr: str, payload: dict, chave=None) -> Path:
        cab = _b64(json.dumps({"alg": "EdDSA", "kid": J.JWK_OFICIAL["kid"]}).encode())
        msg = f"{cab}.{_b64(json.dumps(payload).encode())}".encode()
        p = tmp_path / "t2" / abr[:2] / J.nome_arquivo(abr, 2)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(msg + b"." + _b64((chave or J.chave_teste).sign(msg)).encode())
        return p

    def rodar(soma=SOMA_BU, colunas=COLUNAS) -> tuple[int, int]:
        verif, tsv = tmp_path / "verif.jsonl", tmp_path / "bu.tsv"
        tsv.write_text("\n".join(["\t".join(["abr", *colunas])] + [
            "\t".join([a, *map(str, v[:len(colunas)])]) for a, v in soma.items()]) + "\n")
        a = argparse.Namespace(turno=2, dir=str(tmp_path), totais=None, json_dir=None,
                               saida=str(verif), verif=str(verif), bu=str(tsv))
        cod = J.cmd_verificar(a)
        a.saida = str(tmp_path / "confronto.csv")
        return cod, J.cmd_confrontar(a)

    for abr in SOMA_BU:
        gravar(abr, _payload(abr))
    return argparse.Namespace(gravar=gravar, rodar=rodar, pasta=tmp_path)


def _saida(capsys) -> dict:
    return json.loads(capsys.readouterr().out.strip().splitlines()[-1])


def test_tudo_conferido(caso, capsys):
    assert caso.rodar() == (0, 0)
    assert _saida(capsys) == {"abrangencias": {"br": 1, "uf": 1}, "divergencias": 0,
                              "campos_nao_comparados": {}, "jws_invalidos": 0,
                              "abrangencias_com_bu_sem_jws": []}


def test_divergencia(caso, capsys):
    assert caso.rodar({**SOMA_BU, "ac": [2, 30, 20, 10, 8, 9, 1, 2, 0]}) == (0, 1)
    assert _saida(capsys)["divergencias"] == 2


def test_coluna_ausente_no_tsv(caso, capsys):
    assert caso.rodar(colunas=COLUNAS[:-1]) == (0, 1)
    r = _saida(capsys)
    assert r["divergencias"] == 0 and r["campos_nao_comparados"] == {"outros": 2}


def test_campo_ausente_no_jws(caso, capsys):
    p = _payload("ac")
    del p["v"]["vb"]
    caso.gravar("ac", p)
    assert caso.rodar() == (0, 1)
    assert _saida(capsys)["campos_nao_comparados"] == {"brancos": 1}


def test_assinatura_de_outra_chave(caso, capsys):
    caso.gravar("ac", _payload("ac"), ed25519.Ed25519PrivateKey.generate())
    assert caso.rodar() == (1, 1)
    r = _saida(capsys)
    assert r["divergencias"] == 0 and r["jws_invalidos"] == 1


def test_payload_de_outra_abrangencia(caso):
    caso.gravar("ac", _payload("sp"))
    assert caso.rodar() == (1, 1)


def test_abrangencia_com_bu_e_sem_jws(caso, capsys):
    assert caso.rodar({**SOMA_BU, "sp": SOMA_BU["ac"]}) == (0, 1)
    assert _saida(capsys)["abrangencias_com_bu_sem_jws"] == ["sp"]


def test_nenhum_arquivo(caso):
    for p in caso.pasta.glob("t2/*/*.jws"):
        p.unlink()
    assert caso.rodar({}) == (1, 1)
