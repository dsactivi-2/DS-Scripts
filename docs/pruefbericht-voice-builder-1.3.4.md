# Voice Agent Builder 1.3.4

Graphify bestätigte auf `3fa01ab`, dass eine eigene UUID-Regel beim Upgrade erhalten bleibt. Der nächste Hinweis betraf die Eingabe eines einzelnen Namens für eine alte, umbenannte UUIDv5-Regel. PostgreSQL erwartete an dieser Stelle die Schreibweise einer Liste. [Graphify auf 3fa01ab](https://github.com/dsactivi-2/DS-Scripts/runs/163795125075) · [Prüfbericht zur Vorgängerversion](pruefbericht-voice-builder-1.3.3.md)

Die Migration unterstützt beide Schreibweisen. Benötigt sie eine Freigabe, meldet sie bei falschen Eingaben den Grund und einen gültigen Aufruf. Der Dienstbetreiber kann die erlaubten Regeln vor der Änderung prüfen. Ein Standard-Upgrade benötigt keine Einstellung für umbenannte Regeln. [Rückrufdatenbank aktualisieren](n8n-rueckruf.md#bestehende-installation-aus-120-oder-130-aktualisieren)

Der folgende Befehl führt die ausgelieferten SQL-Abfragen und das Upgrade in einer lokalen PostgreSQL-Laufzeit aus. Weitere Fälle prüfen neue und vorhandene v4/v5-Aufträge, mehrfache Ausführung und den Erhalt eigener Regeln. Im Stammverzeichnis des Repositorys ausführen.

```sh
(cd tests && npm ci --ignore-scripts --no-audit --no-fund && npm run test:callback)
```

Ein zusätzlicher Test auf PostgreSQL 16.16 verwendete dieselben beiden n8n-Abfragen wie der ausgelieferte Workflow. Ein neu erzeugter v4-Auftrag und ein vorhandener v5-Auftrag blieben beim Wiederholen eindeutig. Mit dem Einzelwert `requests_request_id_check_v5` brach die alte Migration mit `22P02` ab. Im neuen Stand konnte der Betreiber die gleichnamige Altregel damit freigeben. Ein tatsächlich fehlerhaftes, benötigtes Array lieferte `22023`, einen Eingabehinweis und einen vollständigen Rollback.

Zwei parallele Datenbanksitzungen prüften die Sperre zu Beginn des Upgrades. Das Einfügen und Lesen von Daten gelang während der Katalogprüfung. Eine konkurrierende Schemaänderung und eine zweite Upgrade-Sperre warteten auf die Freigabe und meldeten beim gesetzten Test-Zeitlimit `55P03`.

Die Projektprüfung bestand mit 130 Python-Tests und allen 17 Archivprüfsummen. Die Datenbankprüfung bestand mit 13 Szenarien. Codex erkannte die neun Skills im entpackten Profil. Die Installation als Plugin aus dem Repository und aus der ZIP bestand jeweils den Selbsttest und lud den Vorlagen-Wizard im Container ohne Netzwerk.

Die Profil-ZIP hat SHA-256 `9ea3d22b93f3f38aa8948f8ac90a41809c227ac50f371ea5b85c28fe443836c9`. [Profil herunterladen](../downloads/Codex-Voice-Agent-Builder-1.3.4.zip) · [Auf dem Mac starten](voice-builder-profil.md)
