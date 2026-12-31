#!/usr/bin/env bash
# Root-only on the target host. Credentials come from the service environment.
set -euo pipefail
umask 077
: "${RESTIC_REPOSITORY:?Restic-Ziel fehlt}" "${RESTIC_PASSWORD_FILE:?Passwortdatei fehlt}" "${BACKUP_PATHS_FILE:?Datei mit Sicherungspfaden fehlt}"
[[ -r "$RESTIC_PASSWORD_FILE" && -r "$BACKUP_PATHS_FILE" ]] || { echo "Sicherungsprofil nicht lesbar." >&2; exit 1; }
paths=()
while IFS= read -r path || [[ -n "$path" ]]; do
  [[ -z "$path" || "$path" == \#* ]] && continue
  [[ "$path" == /* && -e "$path" ]] || { echo "Ungültiger oder fehlender Sicherungspfad: $path" >&2; exit 1; }
  paths+=("$path")
done < "$BACKUP_PATHS_FILE"
(( ${#paths[@]} )) || { echo "Keine Sicherungsquellen." >&2; exit 1; }
for flag in "${BACKUP_POSTGRES:-no}" "${BACKUP_MYSQL:-no}"; do
  [[ "$flag" == yes || "$flag" == no ]] || { echo "Datenbankschalter muss yes oder no sein." >&2; exit 1; }
done
restic snapshots >/dev/null
work=$(mktemp -d)
trap 'rm -rf -- "$work"' EXIT
if [[ -n ${BACKUP_SQLITE:-} && $BACKUP_SQLITE != /* ]]; then
  BACKUP_SQLITE="$PWD/$BACKUP_SQLITE"
fi
cd "$work"
dpkg-query -W > packages.tsv
if [[ ${BACKUP_POSTGRES:-no} == yes ]]; then
  pg_dumpall --no-password > postgres.sql
fi
if [[ ${BACKUP_MYSQL:-no} == yes ]]; then
  mysqldump --single-transaction --all-databases --routines --events > mysql.sql
fi
if [[ -n ${BACKUP_SQLITE:-} ]]; then
  python3 - "$BACKUP_SQLITE" <<'PY'
from contextlib import closing
from pathlib import Path
import sqlite3
import sys

uri = Path(sys.argv[1]).resolve().as_uri() + "?mode=ro"
with closing(sqlite3.connect(uri, uri=True)) as source, closing(sqlite3.connect("memory.sqlite")) as target:
    source.backup(target)
PY
fi
restic backup --tag ds-devops -- "${paths[@]}" .
restic check
