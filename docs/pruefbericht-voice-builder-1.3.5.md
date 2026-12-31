# Voice Agent Builder 1.3.5

Graphify meldete auf `17d1624` zwei neue Befunde. PostgreSQL konnte beim Anlegen einer UUID-Regel während der gesamten Prüfung der Bestandsdaten normale Zugriffe blockieren. Der Build der React-Ansicht nutzte zum Setzen des Produktionsmodus Anführungszeichen, die npm unter Windows anders verarbeitet. [Graphify auf 17d1624](https://github.com/dsactivi-2/DS-Scripts/runs/163801196374) · [Prüfbericht zur Vorgängerversion](pruefbericht-voice-builder-1.3.4.md)

Die Rückrufanleitung beschreibt das Upgrade, die Prüfung einzelner Regeln und die Wiederaufnahme nach einer Unterbrechung. [Anleitung für die Rückrufdatenbank](n8n-rueckruf.md#bestehende-installation-aus-120-oder-130-aktualisieren)

Ein separater PostgreSQL-16.16-Server enthielt 350.001 Bestandsaufträge. Auf `17d1624` warteten ein Lese- und ein Schreibzugriff bei der Schemaänderung bis zum gesetzten Zeitlimit. Mit der Korrektur konnten andere Sitzungen während des laufenden Bestandsscans über die n8n-Abfragen einen v4-Auftrag eintragen und wiederholen sowie bestehende Aufträge lesen. Die Validierung verwendete `ShareUpdateExclusiveLock`. Bei einer fehlerhaften Bestandskennung meldete PostgreSQL `23514`. Nach Korrektur der Daten konnte es dieselbe Regel unter ihrer ursprünglichen Objektkennung validieren.

Im Repository führen diese Befehle die Datenbanktests aus und bauen die Browser-Datei anhand der festgelegten npm-Versionen neu.

```sh
(cd tests && npm ci --ignore-scripts --no-audit --no-fund && npm run test:callback)
(cd plugins/ds-agent-builder/oberflaeche && npm ci --ignore-scripts --no-audit --no-fund && npm run build)
```

Mit dem alten, vollständig erhaltenen Argument nahm esbuild vier Entwicklungsmodule in die Browser-Datei auf. Der neue Build verwendet die eingebaute Produktionsauswahl von esbuild beim Minimieren. Unter Linux erzeugte esbuild 0.28.2 auch bei gesetztem `NODE_ENV=development` das erwartete Produktionsbundle mit 226.665 Bytes und SHA-256 `9ff9e4d46697a2d14e97267808442a55352a013c9bdaa88914562bff6bc25b29`. Der GitHub-Job **Browseransicht unter Windows bauen** führt denselben npm-Build auf einem Windows-Runner aus und vergleicht die erzeugte Datei mit Git. [Prüfungen des Pull Requests](https://github.com/dsactivi-2/DS-Scripts/pull/9/checks)

Lokal bestanden 132 Python-Tests und 16 PostgreSQL-Szenarien. Die Projektprüfung bestätigte alle 18 Archivprüfsummen. Die Installation aus der Profil-ZIP und aus dem Repository bestand jeweils den Selbsttest und lud den Vorlagen-Wizard. Codex erkannte neun Skills im entpackten Profil.

Im ersten [Windows-Lauf](https://github.com/dsactivi-2/DS-Scripts/actions/runs/52910879567/job/163807762536) bestanden Build, Modulprüfung und Dateivergleich. Der nächste Graphify-Review zeigte eine Lücke im Vergleichsschritt, falls die erzeugte Datei im Commit fehlt. Der Workflow liest nun die Bytes direkt aus dem geprüften Git-Commit. Sechs lokale Gegenproben führten diesen Workflow-Schritt aus. Er akzeptierte eine bytegleiche Datei. Er wies eine nur lokal erzeugte Datei, geänderten Inhalt, eine bereits im Index vorgemerkte Änderung, geänderte Zeilenenden und ein fehlendes Bauergebnis zurück.

Die ZIP hat SHA-256 `df34e25fcd87699d19f8ed63c4d7ae2fb565aa84147dfef4f87eecb88670f10e`. [Profil herunterladen](../downloads/Codex-Voice-Agent-Builder-1.3.5.zip) · [Auf dem Mac starten](voice-builder-profil.md)
