"""Local HTTP server shared by the tests that read zips over HTTP."""

from __future__ import annotations

import hashlib
import http.server
import io
import re
import threading
import warnings
import zipfile
from collections import Counter

import pytest


class Servidor:
    """Serves one body on every path, with ETag, Range and If-Range like the TSE CDN."""

    def __init__(self):
        self.corpo, self.etag = bytes(range(256)) * 40, '"a"'
        self.n: Counter = Counter()      # requests received, by method
        self.ignora_range = False        # answer 200 with the whole body to a Range
        self.trocar_em = None            # (method, n): another ETag from that request on
        self.falhar_em: set = set()      # {(method, n)}: those requests answer 503
        self.cortar_em: set = set()      # {(method, n)}: connection closed at half the body
        dono = self

        class H(http.server.BaseHTTPRequestHandler):
            def do_HEAD(self):
                if self._contar():
                    self._enviar(200, dono.corpo, corpo=False)

            def do_GET(self):
                if not self._contar():
                    return
                m = re.match(r"bytes=(\d*)-(\d*)", self.headers.get("Range", ""))
                if not m or dono.ignora_range or self.headers.get("If-Range") not in (
                        None, dono.etag):
                    return self._enviar(200, dono.corpo)
                n = len(dono.corpo)
                ini = int(m[1]) if m[1] else max(0, n - int(m[2]))
                fim = min(int(m[2]), n - 1) if m[1] and m[2] else n - 1
                self._enviar(206, dono.corpo[ini:fim + 1], f"bytes {ini}-{fim}/{n}")

            def _contar(self) -> bool:
                """Count the request; False if it was answered with 503."""
                dono.n[self.command] += 1
                atual = (self.command, dono.n[self.command])
                if atual == dono.trocar_em:
                    dono.etag = '"outro"'
                if atual in dono.falhar_em:
                    self._enviar(503, b"")
                    return False
                return True

            def _enviar(self, status, dados, faixa=None, corpo=True):
                self.send_response(status)
                if dono.etag:
                    self.send_header("ETag", dono.etag)
                self.send_header("Content-Length", str(len(dados)))
                if faixa:
                    self.send_header("Content-Range", faixa)
                self.end_headers()
                if (self.command, dono.n[self.command]) in dono.cortar_em:
                    dados = dados[:len(dados) // 2]
                if corpo:
                    self.wfile.write(dados)

            def log_message(self, *a):
                pass

        self.srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H)
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()
        self.url = f"http://127.0.0.1:{self.srv.server_port}/"

    def publicar(self, membros) -> None:
        """Serve a zip with these members (dict or list of pairs) and its own ETag."""
        buf = io.BytesIO()
        with warnings.catch_warnings(), zipfile.ZipFile(buf, "w") as z:
            warnings.simplefilter("ignore")   # repeated names are one of the cases
            for nome, raw in membros.items() if isinstance(membros, dict) else membros:
                z.writestr(nome, raw)
        self.corpo = buf.getvalue()
        self.etag = f'"{hashlib.md5(self.corpo).hexdigest()}"'


@pytest.fixture
def servidor():
    s = Servidor()
    yield s
    s.srv.shutdown()
