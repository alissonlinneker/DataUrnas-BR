"""Inventory of the 2026 open data files: resource selection and comparison."""

import importlib.util
from pathlib import Path

_P = Path(__file__).resolve().parents[2] / "scripts" / "ele2026" / "inventario_tse.py"
_spec = importlib.util.spec_from_file_location("inventario_tse", _P)
I = importlib.util.module_from_spec(_spec)  # noqa: E741
_spec.loader.exec_module(I)


def test_selects_unique_resources_of_2026():
    r = {"name": "a", "url": "https://x/a.zip", "created": "2026-10-05"}
    catalogo = {"result": {"results": [
        {"name": "resultados-2026", "resources": [r, r, {"name": "vazio", "url": ""}]},
        {"name": "resultados-2022", "resources": [{"name": "b", "url": "https://x/b.zip"}]}]}}
    assert [x["url"] for x in I.recursos_2026(catalogo)] == ["https://x/a.zip"]


def test_comparison_separates_removed_replaced_and_new_files():
    def linha(url, status="200", etag="1"):
        return {"url": url, "status": status, "etag": etag, "tamanho": "10", "last_modified": "d"}

    antigo = [linha("saiu"), linha("igual"), linha("trocado"), linha("caiu")]
    novo = [linha("igual"), linha("trocado", etag="2"), linha("caiu", status="404"), linha("novo")]
    assert I.comparar(antigo, novo) == {"fora_do_catalogo": ["saiu"], "novos": ["novo"],
                                        "deixaram_de_responder": ["caiu"], "alterados": ["trocado"]}
