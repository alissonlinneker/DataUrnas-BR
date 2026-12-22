#!/usr/bin/env bash
# clickhouse-client do contêiner com o usuário do projeto. Roda no servidor.
#   ch.sh "SELECT count() FROM dataurnas.bu_secao"
#   ch.sh < consulta.sql          (várias consultas, separadas por ;)
set -euo pipefail
# The password goes through the environment, never in the command line, where
# any user of the server could read it with ps.
CLICKHOUSE_PASSWORD=$(cat "${DATAURNAS_CH_BASE:-$HOME/dataurnas-ch}/.senha")
export CLICKHOUSE_PASSWORD
if [ $# -gt 0 ]; then
  exec docker exec -i -e CLICKHOUSE_PASSWORD dataurnas-clickhouse clickhouse-client \
    --user dataurnas --database dataurnas -q "$*"
fi
exec docker exec -i -e CLICKHOUSE_PASSWORD dataurnas-clickhouse clickhouse-client \
  --user dataurnas --database dataurnas --multiquery
