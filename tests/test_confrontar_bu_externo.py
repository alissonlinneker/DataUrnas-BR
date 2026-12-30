"""scripts/externo/confrontar_bu_externo.py with the real QR Codes of the fixtures (no network)."""

from __future__ import annotations

import importlib.util
import json
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "scripts" / "externo" / "fixtures"
GOOD = FIXTURES / "qr_sp_72133_0312_0209.txt"
_spec = importlib.util.spec_from_file_location("confrontar_bu_externo",
                                               ROOT / "scripts" / "externo" / "confrontar_bu_externo.py")
M = importlib.util.module_from_spec(_spec)
sys.modules["confrontar_bu_externo"] = M  # dataclasses look the module up by name
_spec.loader.exec_module(M)


def _run(tmp_path: Path, *args) -> tuple[int, dict[str, dict]]:
    """Exit code and result lines by source file."""
    out = tmp_path / "out.json"
    code = M.main([*map(str, args), "--saida-json", str(out)])
    return code, {row["origem"]: row for row in json.loads(out.read_text(encoding="utf-8"))}


def test_self_test_passes():
    assert M.autoteste() == 0


def test_damaged_qr_code_does_not_cancel_the_other_bulletins(tmp_path):
    folder = tmp_path / "qr"
    folder.mkdir()
    text = GOOD.read_text(encoding="ascii")
    (folder / "1_not_ascii.txt").write_text(text.replace("ORIG:", "ORIGé:", 1), encoding="utf-8")
    before, president = text.split("CARG:1 ", 1)
    (folder / "2_not_a_number.txt").write_text(
        before + "CARG:1 " + president.replace(" 22:", " 22:O", 1), encoding="ascii")
    (folder / "3_broken.json").write_text("{", encoding="ascii")
    (folder / "4_good.txt").write_text(text, encoding="ascii")
    code, rows = _run(tmp_path, "--dir", folder)
    assert rows["4_good.txt"]["status"] == "confere"
    for name in ("1_not_ascii.txt", "2_not_a_number.txt"):
        assert rows[name]["status"] == "qr_invalido_ou_incompleto"
        assert any("ilegível" in e for e in rows[name]["erros"])
    assert code == 2  # something could not be read: never "no divergence"


@pytest.mark.parametrize("fixture", ["qr_sp_72133_0312_0209.txt", "qr_mg_46752_0140_0089.txt"])
def test_signature_is_not_authentic_without_the_tse_certificates(tmp_path, fixture):
    # Anyone can sign with a certificate of their own: only the chain up to the TSE proves the origin
    code, rows = _run(tmp_path, "--qr", FIXTURES / fixture, "--dir-ac", tmp_path / "wrong_folder")
    row = rows[fixture]
    assert row["assinatura_ok"] is None and row["status"] == "confere_sem_autenticidade" and code == 2
    assert any("AC" in e for e in row["erros"])
    code, rows = _run(tmp_path, "--qr", FIXTURES / fixture)
    assert rows[fixture]["assinatura_ok"] is True and rows[fixture]["status"] == "confere" and code == 0


def test_success_only_when_every_bulletin_was_compared(tmp_path):
    lines = GOOD.read_text(encoding="ascii").splitlines()
    partial, empty = tmp_path / "partial.txt", tmp_path / "empty.txt"
    partial.write_text(lines[0], encoding="ascii")
    empty.write_text("", encoding="ascii")
    for path in (partial, empty):
        code, rows = _run(tmp_path, "--qr", GOOD, "--qr", path)
        assert rows[path.name]["status"] == "qr_invalido_ou_incompleto" and code == 2


def _second_round(**votes) -> M.BoletimQR:
    """A bulletin of the first section of the published 2nd round table."""
    import duckdb

    uf, mun, zona, secao, urna, aptos, comp, v13, v22, brancos, nulos = duckdb.sql(
        f"""SELECT uf, cd_mun, zona, secao, numero_interno_urna, aptos, comparecimento, v13, v22,
                   brancos, nulos FROM read_parquet('{M.PARQUET_T2}') LIMIT 1""").fetchall()[0]
    bol = M.BoletimQR(origem="t2")
    bol.cabecalho = {"DTPL": "20261025", "TURN": "2", "FASE": "O", "UNFE": uf.upper(), "MUNI": str(int(mun)),
                     "ZONA": str(int(zona)), "SECA": str(int(secao)), "IDUE": str(urna),
                     "APTO": str(aptos), "COMP": str(comp)}
    bol.hash_ok = bol.assinatura_ok = True
    bol.presidente = {"candidatos": {13: v13, 22: v22}, "BRAN": brancos, "NULO": nulos,
                      "TOTC": v13 + v22 + brancos + nulos} | votes
    return bol


def test_second_round_bulletin_is_compared_with_the_second_round_table():
    good = _second_round()
    table = M.carregar_tse_t2([M.chave_secao(good)])
    assert M.comparar(good, *table, M.ESCOPO_T2)["status"] == "confere"
    assert M.comparar(_second_round(BRAN=999), *table, M.ESCOPO_T2)["status"] == "DIVERGE"
    no_votes = _second_round()
    no_votes.presidente = None
    assert M.comparar(no_votes, *table, M.ESCOPO_T2)["status"] == "qr_invalido_ou_incompleto"


def test_wrong_signature_stays_wrong_without_the_tse_certificates():
    text = GOOD.read_text(encoding="ascii")
    pos = text.index("ASSI:") + len("ASSI:") + 20
    forged = text[:pos] + ("0" if text[pos] != "0" else "1") + text[pos + 1:]
    bulletin = M.montar_boletim(forged, "forged")
    M.verificar_assinatura(bulletin, {}, None)
    assert bulletin.assinatura_ok is False


def test_compara_qr_papel_com_imgbu_caractere_a_caractere(tmp_path):
    texto_papel = GOOD.read_text(encoding="ascii")
    imgbu = tmp_path / "o00407-7213303120209.imgbu.dat"
    imgbu.write_text("CABECALHO IMPRESSO\nBU DIGITAL\n" + texto_papel, encoding="latin-1")

    code = M.main(["--qr", str(GOOD), "--imgbu", str(imgbu)])
    assert code == 0

    # um caractere diferente no QR do papel deve ser detectado
    papel_alterado = tmp_path / "papel_alterado.txt"
    pos = texto_papel.find("APTO:")
    papel_alterado.write_text(
        texto_papel[:pos] + "XPTO:" + texto_papel[pos + 5:], encoding="ascii")
    code2 = M.main(["--qr", str(papel_alterado), "--imgbu", str(imgbu)])
    assert code2 == 1


@pytest.mark.parametrize("imgbu_nome,papel_nome,tamanho", [
    ("imgbu_sp_72133_0312_0209.bin", "qr_sp_72133_0312_0209.txt", 5149),
    ("imgbu_mg_46752_0140_0089.bin", "qr_mg_46752_0140_0089.txt", 4980),
])
def test_qr_bitmap_de_imgbu_real_confere_com_o_papel(capsys, imgbu_nome, papel_nome, tamanho):
    pytest.importorskip("zxingcpp")
    imgbu, papel = FIXTURES / imgbu_nome, FIXTURES / papel_nome
    code = M.main(["--qr", str(papel), "--imgbu", str(imgbu)])
    saida = capsys.readouterr().out
    assert code == 0
    assert f"IGUAL    {papel_nome} x {imgbu_nome}  ({tamanho} caracteres)" in saida
    assert len(M.separar_blocos(M.texto_qr_de_imgbu(imgbu))) == 5


def test_papel_de_sp_contra_imgbu_de_mg_avisar_que_nao_e_a_mesma_secao(capsys):
    pytest.importorskip("zxingcpp")
    code = M.main([
        "--qr", str(FIXTURES / "qr_sp_72133_0312_0209.txt"),
        "--imgbu", str(FIXTURES / "imgbu_mg_46752_0140_0089.bin"),
    ])
    saida = capsys.readouterr().out
    assert code == 1
    assert "não é a mesma seção" in saida
    assert "MUNI: papel=72133 imgbu=46752" in saida


def test_ordem_dos_blocos_do_papel_nao_gera_falso_difere(tmp_path, capsys):
    pytest.importorskip("zxingcpp")
    imgbu = FIXTURES / "imgbu_sp_72133_0312_0209.bin"
    papel = FIXTURES / "qr_sp_72133_0312_0209.txt"
    embaralhado = tmp_path / "ordem_troca.txt"
    blocos = M.separar_blocos(papel.read_text(encoding="ascii"))
    embaralhado.write_text("\n".join(reversed(blocos)), encoding="ascii")
    code = M.main(["--qr", str(embaralhado), "--imgbu", str(imgbu)])
    assert code == 0
    assert "IGUAL" in capsys.readouterr().out
    assert M.comparar_qr_imgbu(embaralhado.read_text(encoding="ascii"),
                               M.texto_qr_de_imgbu(imgbu))["iguais"] is True


@pytest.mark.parametrize("campo", ["PLEI", "MUNI", "ZONA", "SECA", "TURN"])
def test_campos_de_secao_e_turno_divergentes_sao_avistados(campo):
    papel = GOOD.read_text(encoding="ascii")
    valor = re.search(rf"\b{campo}:(\d+)\b", papel).group(1)
    alterado = papel.replace(f"{campo}:{valor}", f"{campo}:{int(valor) + 1}", 1)
    resultado = M.comparar_qr_imgbu(alterado, papel)
    assert resultado["iguais"] is False
    assert campo in resultado["secao_divergente"]
    assert resultado["secao_divergente"][campo] == (str(int(valor) + 1), valor)


def test_imgbu_com_dir_avisa_que_dir_e_ignorado(tmp_path, capsys):
    papel = GOOD.read_text(encoding="ascii")
    imgbu = tmp_path / "o00407-7213303120209.imgbu.dat"
    imgbu.write_text("CABECALHO IMPRESSO\nBU DIGITAL\n" + papel, encoding="latin-1")
    diretorio = tmp_path / "outros_qrs"
    diretorio.mkdir()
    (diretorio / "outro.txt").write_text("lixo", encoding="ascii")
    code = M.main(["--qr", str(GOOD), "--imgbu", str(imgbu), "--dir", str(diretorio)])
    captura = capsys.readouterr()
    assert code == 0
    assert "--imgbu ignora --dir" in captura.err
    assert "IGUAL" in captura.out


def test_sem_zxingcpp_mensagem_clara_para_bitmap(monkeypatch):
    monkeypatch.setitem(sys.modules, "zxingcpp", None)
    with pytest.raises(ValueError, match="zxing-cpp"):
        M.texto_qr_de_imgbu(FIXTURES / "imgbu_sp_72133_0312_0209.bin")
