"""Tests for scripts/docs/gerar_ilustracoes.py."""

from __future__ import annotations

import importlib.util
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("gerar_ilustracoes", ROOT / "scripts/docs/gerar_ilustracoes.py")
gerar = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(gerar)


def test_verdict_illustration_lists_every_check_of_the_document():
    text = (ROOT / "docs/veredicto-auditoria-2026.md").read_text(encoding="utf-8")
    numbers = [int(n) for n in re.findall(r"^\| (\d+) \|", text, flags=re.M)]
    assert numbers == list(range(1, len(gerar.VERIFICADO) + 1))


def test_caveat_labels_exist_in_the_check_list():
    # A renamed check would silently get the green mark back
    assert gerar.WITH_CAVEAT <= {label for label, _ in gerar.VERIFICADO}


def test_published_verdict_svg_is_up_to_date():
    svg = (ROOT / "docs/assets/2026-veredicto.svg").read_text(encoding="utf-8")
    assert svg.strip() == gerar.veredicto().strip()


def test_published_certificate_svg_is_up_to_date():
    svg = (ROOT / "docs/assets/2026-certificado-vencido.svg").read_text(encoding="utf-8")
    assert svg.strip() == gerar.certificado_vencido().strip()


def test_covers_follow_the_published_documents():
    # The cover must not drift from the failures document nor from the published counts
    failures = gerar.falhas_de_controle()
    assert [n for n, _, _ in failures] == [1, 2, 5, 3, 4, 6, 7, 8, 11, 12, 9, 10, 13]
    doc = (ROOT / "docs/falhas-de-controle-2026.md").read_text(encoding="utf-8")
    assert gerar.fmt_int(gerar.BUS_CERTIFICADO_VENCIDO) in doc
    assert gerar.PRAZO_VERIFICACAO in doc
    svg = (ROOT / "docs/assets/banner.svg").read_text(encoding="utf-8")
    assert svg.strip() == gerar.banner().strip()
