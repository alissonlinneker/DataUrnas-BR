#!/usr/bin/env bash
# Independent recount of the 998,414 BUs of 2026, with a decoder that shares no code with the project.
# Downloads the release (about 5 GB), checks SHA512SUMS, decodes, recounts and compares.
# Usage: scripts/ele2026/recontagem_independente/run.sh [output dir]
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
REPO=$(cd "$HERE/../../.." && pwd)
mkdir -p "${1:-out}"
OUT=$(cd "${1:-out}" && pwd)
T=$(mktemp -d "${TMPDIR:-/tmp}/recontagem.XXXX")
trap 'rm -rf "$T"' EXIT
U=https://github.com/alissonlinneker/DataUrnas-BR/releases/download/acervo-bu-2026
cd "$T"
curl -sSfL --retry 5 -o SHA512SUMS "$U/SHA512SUMS"
awk '{print $2}' SHA512SUMS | sed 's/^\*//' > lista
xargs -P 8 -I{} curl -sSfL --retry 5 -O "$U/{}" < lista
sha512sum -c --quiet SHA512SUMS
ln -s "$REPO/data/parquet/2026" ref
run() { uv run -q --no-project --with pyarrow --with zstandard --with duckdb --with numpy python "$@"; }
run "$HERE/main.py" "$T" "$OUT"
run "$HERE/compara.py" "$T" "$OUT" | tee "$OUT/comparacao.txt"
