#!/usr/bin/env bash
# Use host-owned configuration and an explicitly installed, verified version.
set -euo pipefail
usage() { echo 'cluster.sh k3s|kubeadm first|control|worker KONFIG [--apply] (K3s --apply braucht INSTALL_K3S_VERSION)' >&2; exit 2; }
[[ $# == 3 || ( $# == 4 && $4 == --apply ) ]] || usage
engine=$1 role=$2 config=$3
case "$role" in first|control|worker) ;; *) usage;; esac
case "$engine" in
 kubeadm)
   if [[ $role == first ]]; then verb=init; else verb=join; fi
   cmd=(kubeadm "$verb" --config "$config");;
 k3s)
   if [[ $role == worker ]]; then service=k3s-agent; kind=agent; else service=k3s; kind=server; fi
   cmd=(systemctl enable --now "$service");;
 *) usage;;
esac

validate_k3s_config() {
  python3 - "$config" "$role" <<'PY'
from pathlib import Path
import sys

try:
    import yaml
except ImportError:
    sys.exit("Für die K3s-Konfigurationsprüfung wird python3-yaml benötigt.")

config = Path(sys.argv[1])
options = {}
for path in [config, *sorted(config.with_name(config.name + ".d").glob("*.yaml"))]:
    try:
        values = yaml.safe_load(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, yaml.YAMLError):
        sys.exit(f"K3s-Konfiguration nicht lesbar oder ungültiges YAML: {path}")
    if values is None:
        continue
    if not isinstance(values, dict):
        sys.exit(f"K3s-Konfiguration muss eine YAML-Zuordnung enthalten: {path}")
    for key in ("cluster-init", "server", "token-file"):
        if key + "+" in values:
            sys.exit(f"K3s-Einzelwert {key} mit seinem vollständigen Wert angeben.")
        if key in values:
            options[key] = values[key]
init = str(options.get("cluster-init", False)).lower()
if init not in {"true", "false"}:
    sys.exit("cluster-init braucht einen booleschen Wert.")
if sys.argv[2] == "first":
    if init != "true":
        sys.exit("Erste Control Plane braucht cluster-init: true.")
elif init == "true":
    sys.exit("Beitrittsknoten darf keinen Cluster initialisieren.")
elif not all(isinstance(options.get(k), str) and options[k].strip() for k in ("server", "token-file")):
    sys.exit("Serveradresse und token-file fehlen.")
PY
}

echo "Geplante Einrichtung: $engine, Rolle $role, Konfiguration $config."
printf '%q ' "${cmd[@]}"; echo
if [[ $# == 3 ]]; then
  if [[ $engine == k3s && -f $config && -r $config ]]; then validate_k3s_config; fi
  exit 0
fi
if [[ $engine == k3s ]]; then
  binary=$(command -v k3s) || { echo 'K3s-Binary fehlt.' >&2; exit 1; }
  : "${INSTALL_K3S_VERSION:?Für --apply den vorgesehenen K3s-Release-Tag setzen.}"
  [[ $binary =~ ^/[a-zA-Z0-9_./-]+$ ]] || { echo 'Ungeeigneter K3s-Binärpfad.' >&2; exit 1; }
  version_output=$("$binary" --version) || { echo 'K3s-Version konnte nicht gelesen werden.' >&2; exit 1; }
  read -r product label installed _ <<< "$version_output"
  [[ $product == k3s && $label == version && -n $installed ]] || { echo 'K3s-Version in der Ausgabe nicht erkennbar.' >&2; exit 1; }
  if [[ $installed != "$INSTALL_K3S_VERSION" ]]; then
    echo "Installierte K3s-Version $installed weicht vom erwarteten Release $INSTALL_K3S_VERSION ab." >&2
    exit 1
  fi
fi
[[ $EUID == 0 && -f "$config" && ! -L "$config" && $(stat -c '%u:%a' "$config") == 0:600 ]] || { echo 'Konfiguration muss root gehören und Modus 0600 haben.' >&2; exit 1; }
if [[ $engine == kubeadm ]]; then
  if [[ $role == control ]]; then
    grep -Eq '^controlPlane:' "$config" || { echo 'JoinConfiguration braucht controlPlane.' >&2; exit 1; }
  elif [[ $role == worker ]] && grep -Eq '^controlPlane:' "$config"; then
    echo 'Worker darf keine controlPlane-Konfiguration haben.' >&2; exit 1
  fi
  kubeadm config validate --config "$config"
  kubeadm "$verb" --dry-run --config "$config"
else
  [[ $config == /etc/rancher/k3s/config.yaml ]] || { echo 'K3s liest /etc/rancher/k3s/config.yaml.' >&2; exit 1; }
  validate_k3s_config
  unit=/etc/systemd/system/$service.service
  if ! systemctl cat "$service" >/dev/null 2>&1; then
    (set -o noclobber; cat > "$unit" <<UNIT
[Unit]
Description=K3s $kind
After=network-online.target
Wants=network-online.target
[Service]
Type=notify
ExecStart=$binary $kind
Restart=always
RestartSec=5
Delegate=yes
KillMode=process
LimitNOFILE=1048576
[Install]
WantedBy=multi-user.target
UNIT
    )
    systemctl daemon-reload
  else
    echo 'Vorhandene K3s-Unit: effektive Optionen vor Übernahme manuell prüfen.' >&2
    exit 1
  fi
fi
"${cmd[@]}"
