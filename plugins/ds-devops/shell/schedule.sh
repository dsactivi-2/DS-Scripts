#!/usr/bin/env bash
set -euo pipefail
action=${1:-plan}
case "$action" in plan|apply) ;; *) echo 'Aufruf: schedule.sh [plan|apply]' >&2; exit 2;; esac
echo 'Tägliche verschlüsselte Restic-Sicherung, zufällige Verzögerung bis 30 Minuten. Einstellungen: /etc/ds-devops/backup.env'
[[ "$action" == apply ]] || exit 0
[[ $EUID == 0 && -r /etc/ds-devops/backup.env ]] || { echo 'Root und /etc/ds-devops/backup.env erforderlich.' >&2; exit 1; }
[[ $(stat -Lc '%u:%a' /etc/ds-devops/backup.env) == 0:600 ]] || { echo 'backup.env benötigt root:root und Modus 0600.' >&2; exit 1; }
source_dir=$(cd -- "$(dirname -- "$0")" && pwd)
install -D -m 0755 "$source_dir/backup.sh" /usr/local/lib/ds-devops/backup.sh
install -m 0644 "$source_dir"/ds-devops-backup.{service,timer} /etc/systemd/system/
systemctl daemon-reload
systemctl start ds-devops-backup.service
systemctl enable --now ds-devops-backup.timer
systemctl list-timers ds-devops-backup.timer
