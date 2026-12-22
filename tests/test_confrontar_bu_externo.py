"""scripts/externo/confrontar_bu_externo.py with the real QR Codes of the fixtures (no network)."""

from __future__ import annotations

import importlib.util
import json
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
    assert row["assinatura_ok"] is None and row["status"] == "confere_sem_autenticidade" and code == 0
    assert any("AC" in e for e in row["erros"])
    code, rows = _run(tmp_path, "--qr", FIXTURES / fixture)
    assert rows[fixture]["assinatura_ok"] is True and rows[fixture]["status"] == "confere" and code == 0


def test_wrong_signature_stays_wrong_without_the_tse_certificates():
    text = GOOD.read_text(encoding="ascii")
    pos = text.index("ASSI:") + len("ASSI:") + 20
    forged = text[:pos] + ("0" if text[pos] != "0" else "1") + text[pos + 1:]
    bulletin = M.montar_boletim(forged, "forged")
    M.verificar_assinatura(bulletin, {}, None)
    assert bulletin.assinatura_ok is False
