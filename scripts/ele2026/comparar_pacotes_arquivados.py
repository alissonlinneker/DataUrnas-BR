"""Compare the 1st round packages archived in October with the ones TSE serves today.

The Internet Archive kept the TSE packages of 2026-10-07. TSE replaced them on 2026-10-22
(and MG and MA again on 2026-11-03). This script reads only the index (central directory)
of each zip, with range requests, and compares every member by name, size and CRC-32.
CRC-32 detects accidental or careless changes; it is not a cryptographic hash.
The exit code is 0 only when every member of every package asked for is equal: the images
that TSE added on 2026-10-22 are differences, so 1 is the expected result.

Usage:
    python scripts/ele2026/comparar_pacotes_arquivados.py --ufs RR,AP --out diferencas.csv
"""

import argparse
import collections
import csv
import http.client
import io
import re
import sys
import time
import urllib.request
import zipfile

URL = ("https://cdn.tse.jus.br/estatistica/sead/eleicoes/eleicoes2026/arqurnatot/"
       "bu_imgbu_logjez_rdv_vscmr_2026_1t_{uf}.zip")
ARCHIVE = "https://web.archive.org/web/{ts}id_/" + URL
# Capture time of each package in the Internet Archive.
CAPTURES = {
    "AC": "20261010194018", "AL": "20261011044310", "AM": "20261011050948",
    "AP": "20261010193816", "CE": "20261011200604", "DF": "20261010221816",
    "ES": "20261011202707", "MA": "20261010194727", "MS": "20261011150201",
    "MT": "20261010194136", "PA": "20261011204402", "PB": "20261010214418",
    "PE": "20261011004728", "PI": "20261010193907", "PR": "20261012114838",
    "RO": "20261010193947", "RR": "20261010193941", "RS": "20261012103450",
    "SC": "20261011110517", "SE": "20261010201109", "SP": "20261011191445",
    "TO": "20261011041250", "ZZ": "20261010201651",
}


def fetch(url: str, spec: str, tries: int = 8) -> tuple[bytes, int, int]:
    """Bytes of one range, its first position and the total size of the file.

    Every refusal or failure is printed before the next try.
    """
    for n in range(tries):
        why = "short or unusable answer"
        try:
            req = urllib.request.Request(url, headers={"Range": f"bytes={spec}"})
            with urllib.request.urlopen(req, timeout=280) as r:
                m = re.match(r"bytes (\d+)-(\d+)/(\d+)", r.headers.get("Content-Range", ""))
                body = r.read()
            if m and len(body) == int(m[2]) - int(m[1]) + 1:
                return body, int(m[1]), int(m[3])
        except (OSError, http.client.HTTPException) as e:   # a cut body is an HTTPException
            why = f"{type(e).__name__}: {e}"
        print(f"try {n + 1} of {tries}, {url.rsplit('/', 1)[-1]} {spec}: {why}",
              file=sys.stderr, flush=True)
        time.sleep(15 * (n + 1))
    raise OSError(f"range {spec} failed: {url}")


class RemoteZip(io.RawIOBase):
    """Read-only file backed by range requests; keeps the tail, where the index is."""

    def __init__(self, url: str):
        self.url = url
        self.buf, self.start, self.size = fetch(url, "-1048576")
        self.pos = 0

    def seekable(self) -> bool:
        return True

    def tell(self) -> int:
        return self.pos

    def seek(self, offset: int, whence: int = 0) -> int:
        self.pos = {0: 0, 1: self.pos, 2: self.size}[whence] + offset
        return self.pos

    def read(self, n: int = -1) -> bytes:
        left = self.size - self.pos
        n = left if n < 0 else min(n, left)
        if self.pos < self.start:
            head, _, size = fetch(self.url, f"{self.pos}-{self.start - 1}")
            if size != self.size:
                raise OSError(f"{self.url} changed during the read: {self.size} -> {size} bytes")
            self.buf, self.start = head + self.buf, self.pos
        out = self.buf[self.pos - self.start:self.pos - self.start + n]
        self.pos += len(out)
        return out


def index(url: str) -> dict[str, tuple[int, int]]:
    """Size and CRC-32 of every member; an empty index or a repeated name is an error."""
    with zipfile.ZipFile(RemoteZip(url)) as z:
        out = {i.filename: (i.file_size, i.CRC) for i in z.infolist()}
        if not out or len(out) != len(z.infolist()):
            raise ValueError(f"{url}: {len(z.infolist())} members, {len(out)} distinct names")
        return out


def compare(old: dict, new: dict) -> list[tuple[str, str]]:
    """(member, status) for every name seen in either version."""
    def status(name):
        if name not in new:
            return "removido"
        if name not in old:
            return "novo"
        return "igual" if old[name] == new[name] else "diferente"
    return [(name, status(name)) for name in sorted(old.keys() | new.keys())]


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--ufs", default=",".join(CAPTURES))
    ap.add_argument("--out", default="diferencas.csv")
    a = ap.parse_args(argv)
    ufs = [u.strip() for u in a.ufs.upper().split(",")]
    if set(ufs) - set(CAPTURES):
        ap.error(f"no archived package for: {sorted(set(ufs) - set(CAPTURES))}")
    differences = 0
    with open(a.out, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["uf", "arquivo", "situacao"])
        for uf in ufs:
            res = compare(index(ARCHIVE.format(ts=CAPTURES[uf], uf=uf)), index(URL.format(uf=uf)))
            w.writerows((uf, n, s) for n, s in res if s != "igual")
            differences += sum(1 for _, s in res if s != "igual")
            count = collections.Counter((n.rsplit("-", 1)[-1], s) for n, s in res)
            print(uf, dict(sorted((f"{k}:{s}", v) for (k, s), v in count.items())), flush=True)
    print(f"{len(ufs)} of the {len(CAPTURES)} archived packages compared, "
          f"{differences} members that differ")
    return 1 if differences else 0


if __name__ == "__main__":
    sys.exit(main())
