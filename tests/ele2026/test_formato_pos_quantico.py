"""Format check of the software signature (ML-DSA-87, FIPS 204)."""

import random
from pathlib import Path

import pytest

from dataurnas.parsers.signature import formato_mldsa87, parse_vsc

FIXTURES = sorted(Path(__file__).resolve().parents[1].rglob("vsc_a*_m*.bin"))


@pytest.mark.parametrize("path", FIXTURES, ids=lambda p: p.name)
def test_software_signatures_follow_mldsa87_and_hardware_ones_do_not(path):
    v = parse_vsc(path.read_bytes())
    sw = [v["sw"]["assinatura"]] + [a["assinatura"] for a in v["sw"]["arquivos"]]
    hw = [a["assinatura"] for a in v["hw"]["arquivos"]]
    assert sw and all(formato_mldsa87(s) for s in sw)
    assert hw and not any(formato_mldsa87(s) for s in hw)


def test_random_bytes_are_not_recognized():
    rng = random.Random(1)
    assert FIXTURES
    assert not any(formato_mldsa87(rng.randbytes(4765)) for _ in range(2000))
    assert not formato_mldsa87(b"\x00" * 4765)
    assert not formato_mldsa87(b"\x01" * 10)
