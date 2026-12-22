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


def test_published_verdict_svg_is_up_to_date():
    svg = (ROOT / "docs/assets/2026-veredicto.svg").read_text(encoding="utf-8")
    assert svg.strip() == gerar.veredicto().strip()
