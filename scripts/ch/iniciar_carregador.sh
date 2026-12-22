#!/usr/bin/env bash
# Inicia o carregador em laço (a cada 5 min) no servidor, desligado do terminal.
# Idempotente: se já houver um carregador vivo, só informa o PID.
#   ~/dataurnas-ch/app/scripts/ch/iniciar_carregador.sh
# Parar: kill "$(cat ~/dataurnas-ch/carregador.pid)"
set -euo pipefail
BASE="${DATAURNAS_CH_BASE:-$HOME/dataurnas-ch}"
PIDF="$BASE/carregador.pid"
# After a server restart the old PID may belong to another program: check the command too.
if [ -s "$PIDF" ] && grep -qaF "scripts/ch/carregar.py" "/proc/$(cat "$PIDF")/cmdline" 2>/dev/null; then
  echo "carregador já rodando: PID $(cat "$PIDF")"
  exit 0
fi
cd "$BASE"
setsid nohup "$BASE/venv/bin/python" "$BASE/app/scripts/ch/carregar.py" \
  --loop "${INTERVALO:-300}" --workers "${WORKERS:-48}" \
  >> "$BASE/carregador.log" 2>&1 < /dev/null &
echo $! > "$PIDF"
# Until the child runs exec, its command line is still the one of this script and
# the check above would not recognize it: wait, so a second call finds it.
for _ in $(seq 50); do
  grep -qaF "scripts/ch/carregar.py" "/proc/$(cat "$PIDF")/cmdline" 2>/dev/null && break
  sleep 0.1
done
echo "carregador iniciado: PID $(cat "$PIDF")"
