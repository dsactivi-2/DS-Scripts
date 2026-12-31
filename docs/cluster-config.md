# Clusterkonfiguration prüfen

DevOps 1.0.4 nutzt `tools/cluster_config.py` intern für den Einstieg `shell/cluster.sh`. Auf Ubuntu werden Python 3 und `python3-yaml` benötigt. Für kubeadm muss die zur geplanten Installation passende Version von `kubeadm` vorhanden sein.

```bash
cd plugins/ds-devops
bash shell/cluster.sh k3s first /etc/rancher/k3s/config.yaml
bash shell/cluster.sh kubeadm worker /pfad/join.yaml
bash shell/cluster.sh k3s worker /etc/rancher/k3s/config.yaml --plan
```

Der normale Aufruf prüft YAML, Rolle und bei kubeadm zusätzlich das native Schema. K3s-Ergänzungen unter `config.yaml.d/*.yaml` gelten in alphabetischer Reihenfolge. `--plan` zeigt nur den vorgesehenen Befehl und benötigt weder Datei noch installierte Clusterwerkzeuge.

Mit `--apply` muss die Hauptdatei root gehören und Modus 0600 haben. Für K3s werden auch der Ergänzungsordner, jede geladene reguläre YAML-Datei und alle übergeordneten Verzeichnisse auf Root-Eigentum und Schutz vor fremden Schreibzugriffen geprüft. Konfigurationspfade dürfen keine symbolischen Verweise enthalten. Das K3s-Binary muss ausführbar sein und in einem geschützten Verzeichnis liegen. Ein root-eigener Verweis im Binärnamen kann auf das geschützte Original zeigen. Vor der Übergabe des aufgelösten Pfads an systemd prüft der Assistent dessen Versionsausgabe gegen `INSTALL_K3S_VERSION`.

Prüffehler erscheinen mit dem betroffenen Schritt oder Pfad im Terminal. Nach Korrektur kannst du die Vorschau wiederholen. Bei bereits installierten Clustern erfordern Upgrade und Rücknahme einen zur Installation passenden Plan. [Clusterbetrieb und Backups](../plugins/ds-devops/knowledge/cluster.md)
