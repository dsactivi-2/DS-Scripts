# DevOps-Agent 1.0.5

Im DS-Scripts-Checkout den lokalen Marktplatz mit `codex plugin marketplace add .` registrieren und `codex plugin add ds-devops@ds-wizards-catalog` ausführen. In Claude Code funktioniert `claude --plugin-dir ./plugins/ds-devops`. Im Chat etwa sagen „Plane die Absicherung meines Ubuntu-Servers. Er läuft über SSH und betreibt PostgreSQL.“ Der Agent fragt nach den tatsächlichen Netzen, Datenquellen, Rollen und Wiederherstellungszielen.

| Werkzeug | Bedienung im Plugin-Verzeichnis | Wirkung |
|---|---|---|
| Host-Assistent | `python3 tools/host.py --help` | Ubuntu mit systemd. Zeigt UFW-Regeln, Journal-Grenzen, Updatepolitik und optional Fail2ban. Erst --apply installiert und konfiguriert. |
| Restic-Sicherung | `bash shell/backup.sh` | Führt mit vorbereitetem Ziel sofort eine Sicherung aus. Optionen, konsistente Datenbankexporte und Rücksicherung stehen im Betriebswissen. |
| Sicherungszeitplan | `bash shell/schedule.sh plan` | Täglichen systemd-Timer planen. apply führt eine erste Sicherung aus. |
| Snapshot | `bash shell/snapshot.sh k3s` | Zeigt die etcd-Snapshot-Aktion. Für Btrfs Quelle und neuen Zielpfad übergeben. --apply führt sie aus. |
| Cluster | `bash shell/cluster.sh k3s first /etc/rancher/k3s/config.yaml` | Vorschau für die erste Control Plane. control und worker dienen dem Beitritt. kubeadm wird mit einer nativen Konfiguration unterstützt. |

Für K3s mit `--apply` muss die Umgebung des Root-Prozesses den gewählten vollständigen Release-Tag in `INSTALL_K3S_VERSION` enthalten. Vor der Diensteinrichtung vergleicht das Skript den Tag einschließlich des K3s-Builds mit der Ausgabe von `k3s --version`.

Die Vorschau benötigt eine lesbare Konfiguration und auf Ubuntu das Paket `python3-yaml`. Sie prüft die Knotenrolle einschließlich aller K3s-Ergänzungen und ruft für kubeadm die native Konfigurationsprüfung auf. Mit `--plan` kannst du dir den Befehl bereits vor der Installation ansehen. K3s unterstützt für den Beitritt sowohl die separate Token-Datei als auch den direkt eingetragenen Wert. Der Assistent verwendet für alle privilegierten kubeadm-Schritte denselben geprüften Programmpfad. Die [Clusterprüfung](cluster-config.md) beschreibt die Dateirechte und das Verhalten bei Fehlern.

Mit `--fail2ban` prüft der Host-Assistent die neue SSH-Regel in einer Kopie der vollständigen fail2ban-Konfiguration. Nach dem Einsetzen prüft er die wirksame Konfiguration erneut. Scheitert dieser Test, stellt er die zuvor installierte Jail-Datei wieder her. Bei der erstmaligen Einrichtung entfernt er die verworfene Regel. Der Dienststart folgt auf den erfolgreichen zweiten Test.

Für Änderungen am Host aktuelle Konfiguration sichern, funktionierenden Konsolenzugang prüfen und aus einer zweiten Sitzung testen. Eine unpassende Firewallregel lässt sich aus der Rettungskonsole zurücknehmen. Geänderte Drop-ins unter /etc aus der vorherigen Sicherung wiederherstellen und betroffene Dienste prüfen. Clusterbeitritt und Wiederherstellung immer am passenden Ziel validieren. Nach einer Teilinstallation die Diagnose und den bestehenden Zustand prüfen.

[Betriebswissen und Backup-Profil](../plugins/ds-devops/knowledge/betrieb.md) · [Clusteraufbau](../plugins/ds-devops/knowledge/cluster.md)
