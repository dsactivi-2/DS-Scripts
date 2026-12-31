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
echo "Geplante Einrichtung: $engine, Rolle $role, Konfiguration $config."
printf '%q ' "${cmd[@]}"; echo
[[ $# == 4 ]] || exit 0
if [[ $engine == k3s ]]; then
  : "${INSTALL_K3S_VERSION:?Für --apply den vorgesehenen K3s-Release-Tag setzen.}"
  binary=$(command -v k3s) || { echo 'K3s-Binary fehlt.' >&2; exit 1; }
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
  if [[ $role == first ]]; then
    grep -Eq '^cluster-init: true$' "$config" || { echo 'Erste Control Plane braucht cluster-init: true.' >&2; exit 1; }
  else
    grep -Eq '^server: .+' "$config" && grep -Eq '^token-file: .+' "$config" || { echo 'Serveradresse und token-file fehlen.' >&2; exit 1; }
    if grep -Eq '^cluster-init: true$' "$config"; then echo 'Beitrittsknoten darf keinen Cluster initialisieren.' >&2; exit 1; fi
  fi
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
