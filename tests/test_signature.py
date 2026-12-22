import hashlib
from pathlib import Path

import pytest

from dataurnas.analyzer.batch import BatchAnalyzer
from dataurnas.analyzer.integrity import IntegrityAnalyzer, auditar_conjunto
from dataurnas.models import SpecVersion
from dataurnas.parsers import ed521, signature
from dataurnas.parsers.asn1_helper import get_compiler
from dataurnas.parsers.signature import (
    SignatureParser,
    modelo_codigo_from_bytes,
    verificar_vsc,
)

FIXTURES_2026 = Path(__file__).parent / "ele2026" / "fixtures"


def _entidade_assinatura(compiler, arquivos: dict[str, bytes]) -> dict:
    conteudo = compiler.encode("Assinatura", {
        "arquivosAssinados": [
            {"nomeArquivo": nome,
             "assinatura": {"tamanho": 64, "hash": h, "assinatura": b"\x00"}}
            for nome, h in arquivos.items()
        ],
    })
    return {
        "dataHoraCriacao": "20221002T170500",
        "versao": 2,
        "autoAssinado": {
            "usuario": {"nomeUsuario": "secao", "serial": 1},
            "algoritmoHash": {"algoritmo": "sha512"},
            "algoritmoAssinatura": {"algoritmo": "ecdsa", "bits": 256},
            "assinatura": {"tamanho": 64, "hash": b"\x01", "assinatura": b"\x02"},
        },
        "conteudoAutoAssinado": bytes(conteudo),
    }


def make_vscmr_2022(arquivos: dict[str, bytes], modelo: str = "ue2020") -> bytes:
    c = get_compiler(SpecVersion.V1, "assinatura")
    ent = _entidade_assinatura(c, arquivos)
    return bytes(c.encode("EntidadeAssinaturaResultado", {
        "modeloUrna": modelo, "assinaturaSW": ent, "assinaturaHW": ent,
    }))


def _tlv(tag: int, content: bytes) -> bytes:
    n = len(content)
    if n < 0x80:
        return bytes([tag, n]) + content
    ln = n.to_bytes((n.bit_length() + 7) // 8, "big")
    return bytes([tag, 0x80 | len(ln)]) + ln + content


def make_vsc_2026(modelo: int = 22) -> bytes:
    """Formato observado em 2026: o modelo vem num SEQUENCE ao final."""
    c = get_compiler(SpecVersion.V1, "assinatura")
    ent = bytes(c.encode("EntidadeAssinatura", _entidade_assinatura(c, {"a-bu.dat": b"\x00"})))
    bloco = _tlv(0x30, _tlv(0x0A, bytes([modelo])) + _tlv(0x0A, b"\x02"))
    return _tlv(0x30, ent + ent + bloco)


def test_modelo_2022(tmp_path):
    path = tmp_path / "o00406-1.vscmr"
    path.write_bytes(make_vscmr_2022({}, modelo="ue2015"))
    assert SignatureParser().get_model(path) == "UE2015"
    assert modelo_codigo_from_bytes(path.read_bytes()) == 15


def test_modelo_2026_no_bloco_final(tmp_path):
    path = tmp_path / "o00001-x-vota.vsc"
    path.write_bytes(make_vsc_2026(22))
    assert SignatureParser().get_model(path) == "UE2022"


@pytest.mark.parametrize("raw", [b"", b"\x04\x00", b"\x30\x05\x0a"])
def test_modelo_bytes_invalidos(raw):
    assert modelo_codigo_from_bytes(raw) is None


def test_extract_file_hashes_le_arquivos_assinados(tmp_path):
    h = hashlib.sha512(b"bu").digest()
    path = tmp_path / "o00406-1.vscmr"
    path.write_bytes(make_vscmr_2022({"o00406-1.bu": h}))
    assert SignatureParser().extract_file_hashes(path) == {"o00406-1.bu": h}


def test_verificacao_ponta_a_ponta(tmp_path):
    (tmp_path / "o00406-1.bu").write_bytes(b"bu")
    (tmp_path / "o00406-1.rdv").write_bytes(b"rdv adulterado")
    (tmp_path / "o00406-1.vscmr").write_bytes(make_vscmr_2022({
        "o00406-1.bu": hashlib.sha512(b"bu").digest(),
        "o00406-1.rdv": hashlib.sha512(b"rdv").digest(),
        "o00406-1.imgbu": hashlib.sha512(b"img").digest(),
    }))
    issues = IntegrityAnalyzer().verify_section_hashes(tmp_path)
    por_arquivo = {i.detalhes["arquivo"]: i.codigo for i in issues}
    assert por_arquivo == {"o00406-1.rdv": "C01", "o00406-1.imgbu": "E01"}


def test_arquivo_assinado_que_o_tse_nao_publica_nao_vira_e01(tmp_path):
    """The 2022 signature lists 7 files (.jufa, .wsqbio...) that are never published."""
    vscmr = FIXTURES_2026.parents[1] / "ele2022/fixtures/vscmr_1t_ac_m01007_z0009_s0001.bin"
    nome = "o00406-0100700090001"
    (tmp_path / f"{nome}.vscmr").write_bytes(vscmr.read_bytes())
    issues, conferidos = IntegrityAnalyzer().check_section_hashes(tmp_path)
    assert conferidos == 0
    assert {i.codigo for i in issues} == {"E01"}
    assert [i.detalhes["arquivo"] for i in issues] == [
        f"{nome}.bu", f"{nome}.rdv", f"{nome}.imgbu", f"{nome}.logjez"]


def test_arquivo_ausente_nao_e_trocado_por_outro_de_nome_parecido(tmp_path):
    """A leftover .part or a .busa must not be hashed in place of the missing file."""
    (tmp_path / "o00406-1.rdv.part").write_bytes(b"pedaco")
    (tmp_path / "o00406-1.busa").write_bytes(b"outro")
    (tmp_path / "o00406-1.vscmr").write_bytes(make_vscmr_2022({
        "o00406-1.rdv": hashlib.sha512(b"rdv").digest(),
        "o00406-1.bu": hashlib.sha512(b"bu").digest(),
    }))
    issues, conferidos = IntegrityAnalyzer().check_section_hashes(tmp_path)
    assert conferidos == 0
    assert [i.codigo for i in issues] == ["E01", "E01"]


def test_hashes_dos_dois_turnos_sao_conferidos(tmp_path):
    for pleito in ("406", "407"):
        (tmp_path / f"o00{pleito}-1.bu").write_bytes(b"adulterado")
        (tmp_path / f"o00{pleito}-1.vscmr").write_bytes(
            make_vscmr_2022({f"o00{pleito}-1.bu": hashlib.sha512(b"bu").digest()}))
    issues, conferidos = IntegrityAnalyzer().check_section_hashes(tmp_path)
    assert conferidos == 2
    assert sorted(i.detalhes["arquivo"] for i in issues) == ["o00406-1.bu", "o00407-1.bu"]
    issues, conferidos = IntegrityAnalyzer().check_section_hashes(tmp_path, "o00407-1")
    assert conferidos == 1 and issues[0].detalhes["arquivo"] == "o00407-1.bu"


def test_assinatura_ausente_ou_sem_lista_e_e01(tmp_path):
    issues, conferidos = IntegrityAnalyzer().check_section_hashes(tmp_path)
    assert (conferidos, [i.codigo for i in issues]) == (0, ["E01"])

    ent = _entidade_assinatura(get_compiler(SpecVersion.V1, "assinatura"), {})
    ent["conteudoAutoAssinado"] = b"\xff\xff"  # unreadable list in both parts
    raw = get_compiler(SpecVersion.V1, "assinatura").encode(
        "EntidadeAssinaturaResultado",
        {"modeloUrna": "ue2020", "assinaturaSW": ent, "assinaturaHW": ent})
    (tmp_path / "o00406-1.vscmr").write_bytes(bytes(raw))
    issues, conferidos = IntegrityAnalyzer().check_section_hashes(tmp_path)
    assert (conferidos, [i.codigo for i in issues]) == (0, ["E01"])


def test_verificar_vsc_arquivo_so_na_parte_sw():
    """The BU is listed only in the SW part, whose signature cannot be verified."""
    vsc = (FIXTURES_2026 / "vsc_ac_m01066_z0004_s0077.bin").read_bytes()
    nome = "o03220ac0106600040077-bu.dat"
    integro = verificar_vsc(vsc, {nome})
    assert integro["assinatura_valida"] is True and integro["motivos"] == []

    original = signature.parse_vsc

    def sem_bu_na_hw(raw):
        v = original(raw)
        v["hw"]["arquivos"] = [a for a in v["hw"]["arquivos"] if a["nome"] != nome]
        return v

    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(signature, "parse_vsc", sem_bu_na_hw)
        r = verificar_vsc(vsc, {nome, "inexistente.dat"})
        todos = verificar_vsc(vsc)  # None = every file
    assert r["assinatura_valida"] is False
    assert any(nome in f and "parte SW" in f for f in r["falhas"])
    assert todos["assinatura_valida"] is False and todos["falhas"] == r["falhas"]
    assert any("inexistente.dat" in m for m in r["motivos"])


def _conjunto_com_duas_assinaturas(bu: bytes) -> dict:
    """Two real signature files, and only the second one lists the BU."""
    ac, am = (FIXTURES_2026 / f"vsc_{n}.bin" for n in ("ac_m01066_z0004_s0077",
                                                       "am_m02550_z0001_s0645"))
    return {"token": "T", "data_hora": "04/10/2026 18:34:08", "arquivos": [
        ("sa", "o03220am0255000010645-sa.vsc", am.read_bytes()),
        ("bu", "o03220ac0106600040077-bu.dat", bu),
        ("vota", "o03220ac0106600040077-vota.vsc", ac.read_bytes()),
    ]}


def test_auditar_conjunto_junta_os_hashes_de_todas_as_assinaturas():
    bu = (FIXTURES_2026 / "bu_ac_m01066_z0004_s0077.bin").read_bytes()
    r = auditar_conjunto({}, _conjunto_com_duas_assinaturas(bu))
    # rdv.dat and log.jez of both lists were not given
    assert {d["categoria"] for d in r["divergencias"]} == {"arquivo_ausente_tse"}
    assert len(r["divergencias"]) == 2 + 3
    assert [x["hash_confere"] for x in r["linhas"]] == [None, True, None]
    assert r["verificacao"]["assinatura_valida"] is True
    assert r["verificacao"]["motivos"] == []


def test_auditar_conjunto_aponta_a_assinatura_que_falhou():
    bu = (FIXTURES_2026 / "bu_ac_m01066_z0004_s0077.bin").read_bytes()
    conjunto = _conjunto_com_duas_assinaturas(bu[:-1] + b"x")
    tp, nome, _ = conjunto["arquivos"][0]
    conjunto["arquivos"][0] = (tp, nome, b"ilegivel")
    r = auditar_conjunto({}, conjunto)
    divs = [(d["categoria"], d["arquivo"]) for d in r["divergencias"]
            if d["categoria"] != "arquivo_ausente_tse"]
    assert divs == [("hash_diverge", "o03220ac0106600040077-bu.dat"),
                    ("assinatura_invalida", "o03220am0255000010645-sa.vsc")]
    assert r["verificacao"]["assinatura_valida"] is False


def test_nome_assinado_pela_urna_e_pelo_sa_confere_com_um_dos_dois(monkeypatch):
    """The RDV of the urn and that of the Sistema de Apuração have the same name."""
    listas = iter([hashlib.sha512(b"rdv da urna").digest(), hashlib.sha512(b"rdv do sa").digest()])
    monkeypatch.setattr(signature, "verificar_vsc", lambda raw, nomes: {
        "assinatura_valida": True, "hashes": {"x-rdv.dat": next(listas)},
        "assinaturas_arquivos": {}, "motivos": [], "falhas": []})
    r = auditar_conjunto({}, {"token": "T", "data_hora": "", "arquivos": [
        ("vota", "x-vota.vsc", b""), ("sa", "x-sa.vsc", b""), ("rdv", "x-rdv.dat", b"rdv do sa")]})
    assert r["divergencias"] == []


def test_verificar_vsc_aponta_bytes_sobrando():
    vsc = (FIXTURES_2026 / "vsc_ac_m01066_z0004_s0077.bin").read_bytes()
    r = verificar_vsc(vsc + b"extra", set())
    assert r["assinatura_valida"] is True
    assert any("bytes" in m for m in r["motivos"])


def test_hashes_do_vsc_de_2026(tmp_path):
    nome = "o03220ac0106600040077"
    (tmp_path / f"{nome}-vota.vsc").write_bytes(
        (FIXTURES_2026 / "vsc_ac_m01066_z0004_s0077.bin").read_bytes())
    (tmp_path / f"{nome}-bu.dat").write_bytes(
        (FIXTURES_2026 / "bu_ac_m01066_z0004_s0077.bin").read_bytes())
    issues, conferidos = IntegrityAnalyzer().check_section_hashes(tmp_path)
    assert conferidos == 1
    assert {i.codigo for i in issues} == {"E01"}  # the files not downloaded


def test_ed521_recusa_chave_de_ordem_baixa():
    """With the neutral point as key, R = s*B would validate any message."""
    neutro = (1).to_bytes(66, "little")
    assinatura = neutro + bytes(66)  # R = neutral, s = 0
    assert ed521.verificar(neutro, b"qualquer mensagem", assinatura) is False


def test_batch_usa_modelo_da_assinatura(raw_tree):
    sec = raw_tree / "sp" / "71072" / "0001" / "0001"
    (sec / "o00406-7107200010001.vscmr").write_bytes(make_vscmr_2022({}, modelo="ue2013"))
    res = BatchAnalyzer(raw_dir=raw_tree).analyze_section(
        sec, bu_file=sec / "o00406-7107200010001.bu")
    assert res["modelo"] == "2013"
