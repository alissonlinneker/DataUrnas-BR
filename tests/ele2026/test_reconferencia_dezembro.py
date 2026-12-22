"""December rechecks: strict DER reader of the independent recount and package comparison."""

import importlib.util
from pathlib import Path

import pytest

_D = Path(__file__).resolve().parents[2] / "scripts" / "ele2026"


def _load(path: Path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


B = _load(_D / "recontagem_independente" / "bu_der.py")
P = _load(_D / "comparar_pacotes_arquivados.py")


def test_reads_a_sequence_and_refuses_leftovers():
    c = B.Cur(bytes.fromhex("3003020105"), 0, 5).sub()
    assert c.int() == 5
    c.done("seq")
    c = B.Cur(bytes.fromhex("3006020105020101"), 0, 8).sub()
    c.int()
    with pytest.raises(B.BuError):
        c.done("seq")


@pytest.mark.parametrize("raw", ["0202", "028101", "02020005", "0200"])
def test_refuses_malformed_integers(raw):
    b = bytes.fromhex(raw)
    with pytest.raises(B.BuError):
        B.Cur(b, 0, len(b)).int()


def test_package_comparison_reports_every_status():
    old = {"a-bu.dat": (1, 1), "b-bu.dat": (1, 1), "c-bu.dat": (1, 1)}
    new = {"a-bu.dat": (1, 1), "b-bu.dat": (1, 2), "d-imgbu.dat": (1, 1)}
    assert dict(P.compare(old, new)) == {
        "a-bu.dat": "igual", "b-bu.dat": "diferente", "c-bu.dat": "removido", "d-imgbu.dat": "novo"}
