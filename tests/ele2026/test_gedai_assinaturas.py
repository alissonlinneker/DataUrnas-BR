"""Signature check of the GEDAI-UE logs, on a file built with the published layout."""

import hashlib
import importlib.util
from pathlib import Path

import pytest
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa

_P = Path(__file__).resolve().parents[2] / "scripts" / "ele2026" / "gedai_assinaturas.py"
_spec = importlib.util.spec_from_file_location("gedai_assinaturas", _P)
G = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(G)

CHAVE = rsa.generate_private_key(public_exponent=65537, key_size=2048)
LOG = b"log da estacao"


def _t(tag: int, *partes: bytes) -> bytes:
    corpo = b"".join(partes)
    n = len(corpo)
    tam = bytes([n]) if n < 128 else bytes([0x82]) + n.to_bytes(2, "big")
    return bytes([tag]) + tam + corpo


def _nome(cn: bytes) -> bytes:
    return _t(0x30, _t(0x31, _t(0x30, _t(0x06, b"\x55\x04\x03"), _t(0x13, cn + b"\0"))))


def _certificado() -> bytes:
    alg = _t(0x30, _t(0x06, bytes.fromhex("2b0601040182dc2c0201")), _t(0x05))
    spki = CHAVE.public_key().public_bytes(serialization.Encoding.DER,
                                           serialization.PublicFormat.SubjectPublicKeyInfo)
    aki = _t(0x30, _t(0x80, b"\xaa" * 32), _t(0x82, b"\x0c"))
    ext = _t(0xA3, _t(0x30, _t(0x30, _t(0x06, b"\x55\x1d\x23"), _t(0x04, aki))))
    validade = _t(0x30, _t(0x17, b"260910185222Z"), _t(0x17, b"290910185222Z"))
    tbs = _t(0x30, _t(0xA0, _t(0x02, b"\x02")), _t(0x02, b"\x01"), alg, _nome(b"Emissor_Teste"),
             validade, _nome(b"titular"), spki, ext)
    return _t(0x30, tbs, alg, _t(0x03, b"\0" + b"\x01" * 132))


def _entidade(assinar, extra: bytes, quando: bytes) -> bytes:
    h = hashlib.sha512(LOG).digest()

    def digest(x):
        return _t(0x30, _t(0x02, b"\x01"), _t(0x04, x), _t(0x04, assinar(x)))

    conteudo = _t(0x30, _t(0x30, _t(0x30, _t(0x1B, b"x-log.jez"), digest(h))))
    auto = _t(0x30, _t(0x30, _t(0x1B, b"u"), _t(0x02, b"\x01")), _t(0x30, _t(0x0A, b"\x04")),
              _t(0x30, _t(0x0A, b"\x01"), _t(0x02, b"\x08\x00")), digest(hashlib.sha512(conteudo).digest()))
    return _t(0x30, _t(0x1B, quando), _t(0x02, b"\x02"), auto, _t(0x04, conteudo), extra)


def _vsc(quando: bytes = b"20261011T192237") -> bytes:
    def assinar(x):
        return CHAVE.sign(x, padding.PKCS1v15(), hashes.SHA256())

    return _t(0x30, _entidade(lambda x: b"cepesc", _t(0x80, b"202607021654"), quando),
              _entidade(assinar, _t(0x81, _certificado()), quando),
              _t(0x30, _t(0x0A, b"\x02"), _t(0x0A, b"\x01")))


def test_valid_log_and_certificate_fields():
    r = G.verificar_log(LOG, _vsc(), {})
    assert r["hash_do_log_confere"] and r["hash_do_conteudo_confere"]
    assert r["assinaturas_validas"] and r["valido_ao_assinar"]
    assert (r["emissor"], r["titular"]) == ("Emissor_Teste", "titular")
    assert (r["aki"], r["serial_do_emissor"]) == ("aa" * 32, 12)
    assert r["ac_publicada_que_assinou"] is None


def test_changed_log_forged_signature_and_expired_certificate_are_caught():
    assert not G.verificar_log(LOG + b"!", _vsc(), {})["hash_do_log_confere"]
    bruto = _vsc()
    assinatura = G.parse_vsc(bruto)["hw"]["assinatura"]
    outro = bruto.replace(assinatura, assinatura[:-1] + bytes([assinatura[-1] ^ 1]))
    assert not G.verificar_log(LOG, outro, {})["assinaturas_validas"]
    assert not G.verificar_log(LOG, _vsc(b"20300101T000000"), {})["valido_ao_assinar"]


def test_unreadable_file_raises():
    with pytest.raises((ValueError, IndexError)):
        G.verificar_log(LOG, b"\x30\x03\x02\x01\x01", {})
