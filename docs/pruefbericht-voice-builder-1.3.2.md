# Voice Agent Builder 1.3.2 · gemeinsame Prüfung des Builders und der LiveKit-Vorlage

Der Test kombiniert den Builder aus [PR #9, e008743](https://github.com/dsactivi-2/DS-Scripts/commit/e00874374318da3c1291eeb6ec40da688d9af9b2) mit dem überarbeiteten Wizard aus [PR #5, 5c4cae7](https://github.com/dsactivi-2/DS-Scripts/commit/5c4cae7ea8d7c18814cb04f2f9b07404fecbbee7). Beide Änderungen betreffen die erzeugten Agentenprojekte.

Beim Bauen meldet der Wizard eine unlesbare Profildatei und eine fehlende Kopieranweisung für das benötigte Python-Paket. Geht ein optionales Gesprächsprofil erst nach der Installation kaputt, kann der Worker den Anruf trotzdem annehmen. Ein Laufzeittest prüft sechs beschädigte Konfigurationen und kontrolliert dabei, dass der Agent seine Grundanweisungen und beide freigegebenen Werkzeuge behält. Jeder neue Anruf bekommt einen eigenen Zustand.

Auch ein Fehler beim Laden eines Presets, beim Erweitern des Prompts oder beim Binden des optionalen Moduls wurde über den registrierten LiveKit-Einstieg geprüft. Der Wissensabruf und die Rückruffunktion stehen dann weiter zur Verfügung. Die Rückruf-Funktion erhielt die vereinbarte Zuordnung zu Mandant, Kontakt und Anruf. Der HTTP-Austausch im Laufzeittest war simuliert.

## Befunde aus dem Graphify-Review auf e008743

| Fall | Beobachtung im korrigierten Stand |
|---|---|
| Alte Datenbank ohne UUID-Prüfung | Das Upgrade ergänzt die Prüfung. Es erkennt auch eine umbenannte Standardprüfung. Bei einer unbekannten Betreiberregel bricht die Transaktion mit einer Diagnose ab. Bestehende Einträge bleiben erhalten. |
| Rückruf mit UUIDv4 | Bereits auf e008743 bestätigte PostgreSQL nach Neuinstallation und nach dem Upgrade aus dem Originalschema denselben Auftrag bei Eintragung und Wiederholung. Die neue CI-Stufe führt sechs PostgreSQL-Szenarien mit beiden n8n-Abfragen aus. |
| Berichtsansicht | Chromium las einen Bericht mit 12.000 Ebenen. Bei schnellen Dateiwechseln bleibt die zuletzt gewählte Datei sichtbar. Ein wörtlicher Feldname mit Punkt und ein verschachtelter Pfad erscheinen in getrennten Zeilen. |
| Skill- und Plugin-Prüfung | Eingerückte Shellbeispiele werden erkannt. Der Engineering-Einstieg las alle neun Skills unter ASCII-Systemeinstellungen. Der Inventartest meldete den Namen eines fehlenden Pflichtfelds vor dem ersten Schreibzugriff. |
| Profile und Archive | Der Diff bleibt bei gleichen Profilen leer. Die Dinko-Inspektion gleicht Importe mit eingecheckten Modulen ab. Vier parallele Paketbauer auf einem simulierten Dateisystem ohne Hardlinks hinterließen ein vollständiges Archiv. |
| Fail2ban | Ein ungültiger Konfigurationsstand erhält die zuvor verwendete Jail-Datei. Die Korrektur aus PR #5 prüft auch die wirksame Zielkonfiguration. |

Lokal bestanden 125 Python-Tests und die sechs PostgreSQL-Szenarien. Die Projektprüfung bestätigte alle 13 Archivprüfsummen. Die Schema- und Sicherheitsprüfung erfasste zwei Workflows, Ruff prüfte 51 Python-Dateien.

Der Builder wurde im Container ohne Netzwerk aus dem Repository-Katalog und aus der Profil-ZIP installiert. In beiden Fällen liefen Selbsttest und Vorlagen-Wizard. Die reproduzierbare ZIP hat SHA-256 `97ead48639e0a495d4bda8f91ba6bbfecac4e00ba7e00e08bdc3f2d58206e8c5`.

Ein echter Telefonanruf und ein Rückruf im Zielkonto gehören zur Abnahme des jeweiligen Kundenprojekts. Die GitHub-Prüfungen sind dem veröffentlichten Commit des betreffenden PRs zugeordnet. [Download](../downloads/Codex-Voice-Agent-Builder-1.3.2.zip) · [Start auf dem Mac](voice-builder-profil.md)
