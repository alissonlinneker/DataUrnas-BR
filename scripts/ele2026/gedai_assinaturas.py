#!/usr/bin/env python3
"""Signature check of the GEDAI-UE station logs published by the TSE (2026).

Each station log comes with a -log.vsc signature file. Checks per station:
  - SHA-512 of the log file equals the hash signed in the SW and HW parts;
  - SHA-512 of the signed content equals the self-signed hash (SW and HW);
  - RSA-2048 signatures of the HW part (content and log) are valid for the
    public key of the certificate embedded in the same file;
  - the certificate was valid at the signing time, and its issuer: name, key
    identifier (AKI) and whether one of the CA certificates kept in
    data/certificados/ac signed it.

What it cannot check: the issuer certificate is not published, so nothing here
proves who created the key. The SW part uses the unpublished CEPESC algorithm.

Usage:
  python scripts/ele2026/gedai_assinaturas.py --gedai <dir> [<dir> ...] \\
      --saida data/parquet/2026/t2/gedai_assinaturas_resumo.json [--workers 28]
"""

from __future__ import annotations

import argparse
import hashlib
import io
import json
import re
import sys
import zipfile
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime, timedelta, timezone
from pathlib import Path

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from dataurnas.parsers import ed521  # noqa: E402
from dataurnas.parsers.signature import (  # noqa: E402
    _ber_tlv,
    _carregar_certificado,
    _chave_ed521_do_certificado,
    _filhos,
    _val,
    parse_vsc,
)

PACOTE = re.compile(r"log_gedai_([12])t_([A-Z]{2})_(\d{12})\.zip$")
BRASILIA = timezone(timedelta(hours=-3))


def _rsa_ok(chave, hash_assinado: bytes, assinatura: bytes) -> bool:
    """RSA PKCS#1 v1.5 with SHA-256 applied to the SHA-512 stored in the file."""
    try:
        chave.verify(assinatura, hash_assinado, padding.PKCS1v15(), hashes.SHA256())
        return True
    except InvalidSignature:
        return False


OID_CN, OID_AKI = "550403", "551d23"  # DER content of 2.5.4.3 and 2.5.29.35


def ler_certificado(raw: bytes) -> dict:
    """Fields of a station certificate, read straight from the DER.

    X.509 libraries reject these certificates: the names are PrintableString
    values with a trailing NUL, a character that type does not allow.
    """
    def dentro(tlv):
        return _filhos(raw, tlv[1], tlv[1] + tlv[2])

    def nome(tlv):
        pares = [dentro(par) for conjunto in dentro(tlv) for par in dentro(conjunto)]
        if [_val(raw, oid).hex() for oid, _ in pares] != [OID_CN]:
            raise ValueError("certificate name is not a single common name")
        return _val(raw, pares[0][1]).decode("latin-1").rstrip("\x00")

    inicio = _ber_tlv(raw, 0)
    cert = dentro(inicio)
    _versao, _serial, alg, emissor, validade, titular, spki, *resto = dentro(cert[0])
    extensoes = {}
    for bloco in (c for c in resto if c[0] == 0xA3):
        for ext in dentro(dentro(bloco)[0]):
            campos = dentro(ext)
            extensoes[_val(raw, campos[0]).hex()] = _val(raw, campos[-1])
    aki = {}
    if OID_AKI in extensoes:
        b = extensoes[OID_AKI]
        _, i, n = _ber_tlv(b, 0)
        aki = {t: _val(b, (t, j, m)) for t, j, m in _filhos(b, i, i + n)}
    antes, depois = (datetime.strptime(_val(raw, c).decode(), "%y%m%d%H%M%SZ").replace(
        tzinfo=timezone.utc) for c in dentro(validade))
    return {
        "titular": nome(titular), "emissor": nome(emissor), "nao_antes": antes, "nao_depois": depois,
        "algoritmo_do_emissor": _val(raw, dentro(alg)[0]).hex(),
        "aki": aki[0x80].hex() if 0x80 in aki else None,
        "serial_do_emissor": int.from_bytes(aki[0x82], "big") if 0x82 in aki else None,
        "chave": serialization.load_der_public_key(raw[titular[1] + titular[2]:spki[1] + spki[2]]),
        "tbs": raw[inicio[1]:cert[0][1] + cert[0][2]],
        "assinatura": _val(raw, cert[2])[1:],  # drops the unused-bits octet
        "sha256": hashlib.sha256(raw[:inicio[1] + inicio[2]]).hexdigest(),
    }


def acs_ed521(pasta: Path) -> dict[str, bytes]:
    """Ed521 public keys of the published CA certificates, by file name."""
    out = {}
    for p in sorted(pasta.glob("*.pem")):
        der = _carregar_certificado(p.read_bytes()).public_bytes(serialization.Encoding.DER)
        chave = _chave_ed521_do_certificado(der)
        if chave is not None and len(chave) == ed521.TAMANHO_CHAVE:
            out[p.stem] = chave
    return out


def verificar_log(jez: bytes, vsc: bytes, acs: dict[str, bytes]) -> dict:
    """All checks of one station log. Raises ValueError/IndexError on an unreadable file."""
    v = parse_vsc(vsc)
    sw, hw = v["sw"], v["hw"]
    digest = hashlib.sha512(jez).digest()
    cert = ler_certificado(hw["certificado"])
    chave = cert["chave"]
    # The signing time is in UTC: the packages were closed 3 hours before the latest one of each
    assinado_em = datetime.strptime(hw["data_hora"], "%Y%m%dT%H%M%S").replace(tzinfo=timezone.utc)
    return {
        "hash_do_log_confere": all([a["hash"] for a in p["arquivos"]] == [digest] for p in (sw, hw)),
        "hash_do_conteudo_confere": all(
            hashlib.sha512(p["conteudo"]).digest() == p["hash"] for p in (sw, hw)),
        "assinaturas_validas": _rsa_ok(chave, hw["hash"], hw["assinatura"]) and all(
            _rsa_ok(chave, a["hash"], a["assinatura"]) for a in hw["arquivos"]),
        "algoritmo_hw": f"{hw['algoritmo_assinatura']}-{chave.key_size}",
        "algoritmo_sw": f"{sw['algoritmo_assinatura']}, usuário {sw['usuario']}, chaves {sw['conjunto_chave']}",
        **{c: cert[c] for c in ("titular", "emissor", "algoritmo_do_emissor", "aki", "serial_do_emissor")},
        "ac_publicada_que_assinou": next(
            (n for n, k in acs.items() if ed521.verificar(k, cert["tbs"], cert["assinatura"])), None),
        "valido_ao_assinar": cert["nao_antes"] <= assinado_em <= cert["nao_depois"],
        "nao_antes": cert["nao_antes"].isoformat(),
        "nao_depois": cert["nao_depois"].isoformat(),
        "assinado_em": assinado_em.astimezone(BRASILIA).isoformat(),
        "cert": cert["sha256"],
        "chave": hashlib.sha256(f"{chave.public_numbers().n:x}".encode()).hexdigest(),
    }


def verificar_pacote(args: tuple[str, dict[str, bytes]]) -> list[dict]:
    caminho, acs = args
    turno, uf, versao = PACOTE.search(caminho).groups()
    out = []
    with zipfile.ZipFile(caminho) as z:
        for nome in z.namelist():
            if not nome.endswith("-log.jez"):
                continue
            base = {"pacote": f"{turno}t {versao}", "uf": uf, "entrada": nome}
            try:
                with zipfile.ZipFile(io.BytesIO(z.read(nome))) as e:
                    por_tipo = {n.rsplit(".", 1)[-1]: e.read(n) for n in e.namelist()}
                base.update(verificar_log(por_tipo["jez"], por_tipo["vsc"], acs))
            except (KeyError, ValueError, IndexError, zipfile.BadZipFile) as erro:
                base["erro"] = f"{type(erro).__name__}: {erro}"
            out.append(base)
    return out


def _estacao(entrada: str) -> str:
    """Station identity across packages: the entry name without the ballot number."""
    return re.sub(r"-0322[01]-", "-", entrada)


def resumir(regs: list[dict]) -> dict:
    conta = lambda c, rs: {str(k): n for k, n in Counter(r[c] for r in rs).most_common()}  # noqa: E731
    out: dict = {"pacotes": {}}
    por_pacote = defaultdict(list)
    for r in regs:
        por_pacote[r["pacote"]].append(r)
    for pacote, rs in sorted(por_pacote.items(), key=lambda x: x[0]):
        ok = [r for r in rs if "erro" not in r]
        out["pacotes"][pacote] = {
            "ufs": len({r["uf"] for r in rs}), "logs": len(rs), "ilegiveis": len(rs) - len(ok),
            **{c: sum(r[c] for r in ok) for c in ("hash_do_log_confere", "hash_do_conteudo_confere",
                                                  "assinaturas_validas", "valido_ao_assinar")},
            "certificados_distintos": len({r["cert"] for r in ok}),
            "assinado_em_min": min((r["assinado_em"] for r in ok), default=None),
            "assinado_em_max": max((r["assinado_em"] for r in ok), default=None),
        }
    ok = [r for r in regs if "erro" not in r]
    for c in ("titular", "emissor", "algoritmo_hw", "algoritmo_sw",
              "algoritmo_do_emissor", "aki", "serial_do_emissor", "ac_publicada_que_assinou"):
        out[c] = conta(c, ok)
    unicos = {r["cert"]: r for r in ok}.values()
    dias = Counter((datetime.fromisoformat(r["nao_depois"]) - datetime.fromisoformat(r["nao_antes"])).days
                   for r in unicos)
    out["certificados"] = {
        "distintos": len(unicos), "nao_antes_min": min(r["nao_antes"] for r in unicos),
        "nao_antes_max": max(r["nao_antes"] for r in unicos),
        "nao_depois_min": min(r["nao_depois"] for r in unicos),
        "nao_depois_max": max(r["nao_depois"] for r in unicos),
        "validade_dias": {str(k): n for k, n in dias.items()},
    }
    estacoes, certs = defaultdict(set), defaultdict(set)
    for r in ok:
        estacoes[_estacao(r["entrada"])].add(r["chave"])
        certs[r["chave"]].add(_estacao(r["entrada"]))
    out["estacoes"] = len(estacoes)
    out["estacoes_com_mais_de_uma_chave"] = sum(len(c) > 1 for c in estacoes.values())
    chaves = {p: {_estacao(r["entrada"]): r["chave"] for r in rs if "erro" not in r}
              for p, rs in por_pacote.items()}
    # Package names sort by round, then day: all four are from October 2026.
    ordem = sorted(chaves)
    out["troca_de_chave_entre_pacotes"] = {
        f"{a} -> {b}": {"estacoes_em_ambos": len(chaves[a].keys() & chaves[b].keys()),
                        "mudaram": sum(chaves[a][e] != chaves[b][e] for e in chaves[a].keys() & chaves[b].keys())}
        for a, b in zip(ordem, ordem[1:], strict=False)}
    out["chaves_em_mais_de_uma_estacao"] = sorted(sorted(e) for e in certs.values() if len(e) > 1)
    testes = ("hash_do_log_confere", "hash_do_conteudo_confere", "assinaturas_validas", "valido_ao_assinar")
    out["falhas"] = [{k: r.get(k) for k in ("pacote", "entrada", "erro", *testes, "assinado_em", "nao_antes")}
                     for r in regs if "erro" in r or not all(r[c] for c in testes)]
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--gedai", type=Path, nargs="+", required=True)
    ap.add_argument("--saida", type=Path, required=True)
    ap.add_argument("--workers", type=int, default=8)
    a = ap.parse_args()
    pacotes = sorted(str(p) for d in a.gedai for p in d.glob("log_gedai_*.zip") if PACOTE.search(str(p)))
    if not pacotes:
        raise SystemExit("no GEDAI package found")
    acs = acs_ed521(ROOT / "data/certificados/ac")
    with ProcessPoolExecutor(a.workers) as ex:
        regs = [r for rs in ex.map(verificar_pacote, [(p, acs) for p in pacotes]) for r in rs]
    resumo = {"acs_publicadas_testadas": sorted(acs), **resumir(regs)}
    a.saida.write_text(json.dumps(resumo, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(resumo, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
