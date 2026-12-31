#!/usr/bin/env bash
set -euo pipefail
usage() { echo 'snapshot.sh btrfs QUELLE ZIEL [--apply] | k3s [--apply]' >&2; exit 2; }
case "${1:-}" in
 btrfs)
   [[ $# == 3 || ( $# == 4 && $4 == --apply ) ]] || usage
   echo "Schreibgeschützter Btrfs-Snapshot: $2 → $3"
   [[ $# == 4 ]] || exit 0
   [[ ! -e "$3" && ! -L "$3" ]] || { echo 'Ziel existiert bereits.' >&2; exit 1; }
   btrfs subvolume show "$2" >/dev/null
   btrfs subvolume snapshot -r "$2" "$3"
   btrfs subvolume show "$3" ;;
 k3s)
   [[ $# == 1 || ( $# == 2 && $2 == --apply ) ]] || usage
   echo 'K3s: Snapshot des eingebetteten etcd anlegen und auflisten.'
   [[ $# == 2 ]] || exit 0
   k3s etcd-snapshot save
   k3s etcd-snapshot ls ;;
 *) usage ;;
esac
