"""Checks the TSE certificate authorities against their own published rules.

The rules are the "DPC-PC" documents in docs/fontes-oficiais/autoridades-certificadoras. This
script reads the certificates and revocation lists (CRL) saved with them and the certificate of
every voting machine, and answers:

1. Does each authority certificate check with its issuer, up to the root?
2. Is each revocation list signed by its authority, and was any signed after the authority expired?
3. Was any revoked certificate used in 2022 or 2026?
4. How many voting machine certificates were issued after the AC URNA expired, and how many of
   them before the PDF with the exception rule was created, and before the opinion that approved it?
5. Does any machine number appear with two certificates between 2022 and 2026?

The 2nd round table is written by certificados_t2.py and is not in the repository because of its
size. Without it, use --sem-t2: the result is printed and the published file is not changed.

Usage:
    python scripts/ele2026/conferir_regras_ac.py [--t2 FILE | --sem-t2] [--saida FILE]
"""

import argparse
import json
import re
import sys
from datetime import UTC, datetime
from pathlib import Path

import pandas as pd
from cryptography import x509
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.serialization import Encoding

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from dataurnas.parsers import ed521  # noqa: E402
from dataurnas.parsers import signature as S  # noqa: E402

FONTES = ROOT / "docs/fontes-oficiais/autoridades-certificadoras"
T2022 = ROOT / "data/parquet/2022/integridade/secoes.parquet"
T1 = ROOT / "data/parquet/2026/integridade/secoes.parquet"
T2 = ROOT / "data/parquet/2026/t2/certificados/secoes.parquet"
SAIDA = ROOT / "data/parquet/2026/t2/ac_urna_vencida/regras_ac.json"
# CreationDate of DPC-PC-ACURNA.pdf, the file that has the exception rule (item 6.3.2)
PDF_EXCECAO = datetime(2026, 9, 3, 15, 56, 24, tzinfo=UTC)
# CreationDate of the file stored as SEI document 3750964. SEI numbers grow with time, and opinion
# CTTI 388, which approved the rule text with the exception, is SEI 3756469: it is newer than this.
PARECER_388_DEPOIS_DE = datetime(2026, 8, 27, 20, 7, 35, tzinfo=UTC)
# authority name -> (file name, file name of the issuer)
CADEIA = {
    "AC RAIZ UE": ("acraizue", "acraizue"), "AC URNA": ("acurna", "acraizue"),
    "AC RAIZ UE v2": ("acraizuev2", "acraizuev2"), "AC URNA v2": ("acurnav2", "acraizuev2"),
    "AC UE2020": ("acue2020", "acurnav2"), "AC UE2022": ("acue2022", "acurnav2"),
}
SERIE = re.compile(r"[1-9a-f][0-9a-f]*")


def ler_ac(arquivo: str) -> x509.Certificate:
    return x509.load_pem_x509_certificate((FONTES / f"{arquivo}.crt").read_bytes())


def confere(assinado: x509.Certificate | x509.CertificateRevocationList, ac: x509.Certificate) -> bool:
    """True if a certificate or revocation list was signed with the authority key."""
    if assinado.signature_algorithm_oid.dotted_string == S.OID_ED521:
        chave = S._chave_ed521_do_certificado(ac.public_bytes(Encoding.DER))
        tbs = (assinado.tbs_certificate_bytes if isinstance(assinado, x509.Certificate)
               else assinado.tbs_certlist_bytes)
        return bool(chave) and ed521.verificar(chave, tbs, assinado.signature)
    if isinstance(assinado, x509.CertificateRevocationList):
        try:
            return assinado.is_signature_valid(ac.public_key())
        except (TypeError, ValueError):  # key of another algorithm
            return False
    try:
        assinado.verify_directly_issued_by(ac)
        return True
    except (InvalidSignature, TypeError, ValueError):
        return False


def autoridade(nome: str) -> dict:
    """Chain and revocation list of one authority."""
    arquivo, emissor = CADEIA[nome]
    ac = ler_ac(arquivo)
    lcr = x509.load_der_x509_crl((FONTES / f"{arquivo}.crl").read_bytes())
    fim = ac.not_valid_after_utc
    return {
        "valida_ate": fim.isoformat(),
        "assinada_pelo_emissor": confere(ac, ler_ac(emissor)),
        "lcr": {
            "numero": lcr.extensions.get_extension_for_class(x509.CRLNumber).value.crl_number,
            "assinatura_confere": confere(lcr, ac),
            "emitida_em": lcr.last_update_utc.isoformat(),
            "proxima_ate": lcr.next_update_utc.isoformat(),
            "dias_apos_vencimento_da_ac": max(0, (lcr.last_update_utc.date() - fim.date()).days),
            "revogados": [{"serie": f"{r.serial_number:x}", "revogado_em": r.revocation_date_utc.isoformat()}
                          for r in lcr],
        },
    }


def certificados(caminho: Path) -> pd.DataFrame:
    """Distinct certificates of a section table: machine (cn), authority, serial and SHA-256.

    Rows with no certificate at all are sections without a signature file; a row with only part
    of the certificate is an error, not a section to skip.
    """
    d = pd.read_parquet(caminho)
    if "cert_serial" in d.columns:
        d = d.dropna(subset=["cert_subject", "cert_issuer", "cert_serial", "cert_sha256"], how="all")
        d = pd.DataFrame({
            "cn": d.cert_subject.str.extract(r"CN=([^,]+)")[0].str.strip().str.lower(),
            "ac": d.cert_issuer.str.extract(r"CN=(AC [^,]+)")[0],
            "serie": d.cert_serial.str.lower(), "sha256": d.cert_sha256})
    else:
        d = pd.DataFrame({"cn": d.cn.str.lower(), "ac": d.emissor, "serie": d.serial.str.lower(),
                          "sha256": d.cert_sha256, "emitido": d.not_before})
    if d.empty or d.isna().any().any():
        raise ValueError(f"{caminho}: empty table or incomplete certificate")
    if not d.serie.str.fullmatch(SERIE).all():
        raise ValueError(f"{caminho}: serial is not plain hexadecimal")
    if fora := set(d.ac) - set(CADEIA):
        raise ValueError(f"{caminho}: unknown authority {sorted(fora)}")
    return d.drop_duplicates("sha256").reset_index(drop=True)


def usados(tabela: pd.DataFrame, revogados: dict[str, list[str]]) -> dict:
    """Machines whose certificate is in the revocation list of its own authority."""
    achados = []
    for ac, series in revogados.items():
        achados += list(tabela.cn[(tabela.ac == ac) & tabela.serie.isin(series)])
    return {"certificados_conferidos": len(tabela), "com_certificado_revogado": sorted(achados)}


def numeros_repetidos(*tabelas: pd.DataFrame) -> dict:
    """Machine numbers seen in every table and numbers that appear with two certificates."""
    comuns = set(tabelas[0].cn).intersection(*(t.cn for t in tabelas[1:]))
    if not comuns:
        raise ValueError("no machine number in common: the tables do not match")
    todos = pd.concat(tabelas).drop_duplicates(["cn", "sha256"])
    return {"numeros_em_comum": len(comuns), "numeros_no_total": int(todos.cn.nunique()),
            "com_dois_certificados": int((todos.groupby("cn").size() > 1).sum())}


def conferir(t2: Path | None) -> dict:
    acs = {nome: autoridade(nome) for nome in CADEIA}
    revogados = {nome: [r["serie"] for r in a["lcr"]["revogados"]] for nome, a in acs.items()}
    c22, c1 = certificados(T2022), certificados(T1)
    res = {"autoridades": acs,
           "revogados_usados": {"2022": usados(c22, revogados), "2026_1t": usados(c1, revogados)},
           "numeros_2022_e_2026_1t": numeros_repetidos(c22, c1)}
    if t2 is None:
        return res
    c2 = certificados(t2)
    c26 = pd.concat([c1, c2]).drop_duplicates("sha256")
    tardios = c2[(c2.ac == "AC URNA") & (c2.emitido > pd.Timestamp(acs["AC URNA"]["valida_ate"]))]
    res["revogados_usados"]["2026_2t"] = usados(c2, revogados)
    res["numeros_1t_e_2t"] = numeros_repetidos(c1, c2)
    res["numeros_2022_e_2026"] = numeros_repetidos(c22, c26)
    res["emitidos_apos_vencimento_2t"] = {
        "total": len(tardios),
        "antes_do_pdf_da_excecao": int((tardios.emitido < pd.Timestamp(PDF_EXCECAO)).sum()),
        "antes_do_parecer_388": int((tardios.emitido < pd.Timestamp(PARECER_388_DEPOIS_DE)).sum()),
        "primeiro": tardios.emitido.min().isoformat(), "ultimo": tardios.emitido.max().isoformat()}
    return res


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    g = p.add_mutually_exclusive_group()
    g.add_argument("--t2", type=Path, default=T2)
    g.add_argument("--sem-t2", action="store_true", help="only what is in the repository; prints, does not save")
    p.add_argument("--saida", type=Path, default=SAIDA)
    a = p.parse_args()
    if not a.sem_t2 and not a.t2.exists():
        p.error(f"{a.t2} not found: run certificados_t2.py first or use --sem-t2")
    texto = json.dumps(conferir(None if a.sem_t2 else a.t2), ensure_ascii=False, indent=2) + "\n"
    if not a.sem_t2:
        a.saida.write_text(texto, encoding="utf-8")
    print(texto)


if __name__ == "__main__":
    main()
