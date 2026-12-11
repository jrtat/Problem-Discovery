#!/usr/bin/env bash
# Start / stop / status of the local Postgres used by auto-ontology (127.0.0.1 only).
#   EOB_T1_HOME=<dir> bash scripts/pg.sh start|stop|status
set -euo pipefail
: "${EOB_T1_HOME:?set EOB_T1_HOME}"
PG="$EOB_T1_HOME/envs/pg/bin"; D="$EOB_T1_HOME/pg/data"; PORT=${EOB_PG_PORT:-55432}
case "${1:-status}" in
  start)
    if "$PG/pg_ctl" -D "$D" status >/dev/null 2>&1; then echo "postgres already running"; exit 0; fi
    mkdir -p "$EOB_T1_HOME/pg/sock"
    "$PG/pg_ctl" -D "$D" -l "$EOB_T1_HOME/pg/postgres.log" -w start \
      -o "-c listen_addresses=127.0.0.1 -p $PORT -k $EOB_T1_HOME/pg/sock" ;;
  stop) "$PG/pg_ctl" -D "$D" -m fast stop ;;
  status) "$PG/pg_ctl" -D "$D" status ;;
esac
