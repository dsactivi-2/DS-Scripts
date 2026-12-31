#!/bin/bash
# Use host-owned configuration and an explicitly installed, verified version.
set -euo pipefail
usage() { echo 'cluster.sh k3s|kubeadm first|control|worker KONFIG [--plan|--apply] (K3s --apply braucht INSTALL_K3S_VERSION)' >&2; exit 2; }
[[ $# == 3 || ( $# == 4 && ( $4 == --plan || $4 == --apply ) ) ]] || usage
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

echo "Geplante Einrichtung: $engine, Rolle $role, Konfiguration $config."
printf '%q ' "${cmd[@]}"; echo
mode=${4:-check}
[[ $mode != --plan ]] || exit 0
if [[ $engine == k3s && $mode == --apply ]]; then
  binary=$(type -P k3s) || { echo 'K3s-Binary fehlt.' >&2; exit 1; }
fi
if [[ $mode == --apply ]]; then
  [[ $EUID == 0 ]] || { echo 'Für --apply sind Rootrechte erforderlich.' >&2; exit 1; }
fi
python=python3
if [[ $EUID == 0 ]]; then
  export PATH=/usr/sbin:/usr/bin:/sbin:/bin
  python=/usr/bin/python3
fi
helper="$(dirname -- "${BASH_SOURCE[0]}")/../tools/cluster_config.py"
if [[ $engine == k3s && $mode == --apply ]]; then
  [[ $config == /etc/rancher/k3s/config.yaml ]] || { echo 'K3s liest /etc/rancher/k3s/config.yaml.' >&2; exit 1; }
  : "${INSTALL_K3S_VERSION:?Für --apply den vorgesehenen K3s-Release-Tag setzen.}"
fi
if [[ $engine == kubeadm ]]; then
  binary=$("$python" -I "$helper" kubeadm "$config" "$role" "$mode")
  [[ $mode == --apply ]] || exit 0
  "$binary" "$verb" --dry-run --config "$config"
  cmd=("$binary" "$verb" --config "$config")
else
  "$python" -I "$helper" k3s "$config" "$role" "$mode"
  [[ $mode == --apply ]] || exit 0
  binary=$("$python" -I "$helper" binary "$binary" "$INSTALL_K3S_VERSION")
  unit=/etc/systemd/system/$service.service
  if ! systemctl cat "$service" >/dev/null 2>&1; then
    (set -o noclobber; cat > "$unit" <<UNIT
[Unit]
Description=K3s $kind
After=network-online.target
Wants=network-online.target
[Service]
Type=notify
ExecStart=$binary $kind --config $config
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
