# Voice Agent Builder 1.3.1 · DS-Scripts PR #9

Graphify meldete beim Ausgangscommit `1b9687b4d6102102cf8c8e1435ab1b8a3f77a356` zwei Befunde mit hoher Priorität, elf mit mittlerer und vier mit niedriger. Dieser Bericht beschreibt die Korrekturen und die Prüfungen für das neue Paket. Die GitHub-Prüfungen und der externe Review sind auf der [Seite von PR #9](https://github.com/dsactivi-2/DS-Scripts/pull/9/checks) dem jeweiligen Commit zugeordnet.

| Bereich | Korrektur und Nachweis |
|---|---|
| Rückrufe mit n8n und PostgreSQL | Beide Tabellen erzwingen die Mandantenregeln auch für den gewöhnlichen Tabelleneigentümer. Schema, Migration und n8n akzeptieren die verwendeten UUID-Versionen 4 und 5. Eine lokale PostgreSQL-Engine prüfte Neuanlage, zweimalige Migration, Zugriff mit zwei Mandanten und den Erhalt vorhandener Daten. [Betrieb und Migration](n8n-rueckruf.md) |
| Bauplan und Module | Der Katalog behält funktionsfähige Leseadapter. Die Modulprüfung liefert die ermittelten Abhängigkeiten auch dann, wenn eine Nachbardatei einen Lesefehler hat. Der Bericht nennt die betreffende Datei. |
| Gesprächstraining und Wissensvergleich | Zusätzliche Leerzeichen im Transkript verändern die Erkennung von Nebenfragen nicht. Beim synthetischen Vergleich können alle drei Suchverfahren beide für eine Antwort nötigen Belege finden. |
| Berichtsansicht | Der Vergleich unterscheidet Zahlen von Text, verschachtelte Schlüssel von Namen mit Punkten sowie Listen von Objekten. Die gebaute Ansicht wurde in Chromium in Desktop- und Mobilbreite geprüft. |
| Profile, Skills und ZIPs | Die Prüfungen verarbeiten UTF-8 und mehrzeilige YAML-Beschreibungen. Kopierte Connectoren bewahren ihre Kodierung. Eine vorhandene fremde Python-Umgebung bleibt geschützt. Die Paketierung verarbeitet mehrere Inventarblöcke und erklärt den nächsten Schritt bei fehlendem Archiv. |
| Entwicklungswerkzeuge | Engineering 1.1.2 und der Inventarabgleich prüfen Metadaten und externe Katalogeinträge. DevOps 1.0.2 prüft die K3s-Version vor der Einrichtung, sichert relative SQLite-Pfade vom Startverzeichnis aus und validiert die neue Fail2ban-Konfiguration vor dem Austausch. K3s wurde mit einem simulierten Programm geprüft, Fail2ban mit dem Client 1.1.0 in einem temporären Verzeichnis. |

## Lokale Abnahme

- Die Projektprüfung lief unter Python 3.13. Alle 109 Tests, die Paketabhängigkeiten, die Plugin-Prüfungen und die Prüfsummen der zehn Downloadarchive bestanden.
- `python scripts/validate_automation.py` prüfte zwei Workflowdateien mit Schema-Prüfung und zizmor sowie 50 Python-Dateien mit Ruff. Die bestehende zizmor-Konfiguration unterdrückte drei Befunde.
- Die Codex-CLI erkannte alle neun projektspezifischen Skills. In zwei Containern ohne Netzwerk installierte Codex das Plugin aus dem Repo-Katalog und aus der entpackten ZIP. Die Selbsttests und der Vorlagen-Wizard liefen aus beiden installierten Plugins.
- Zwei getrennte Paketbauten lieferten dieselbe [ZIP](../downloads/Codex-Voice-Agent-Builder-1.3.1.zip). SHA-256 `3549ead811695d159e71910f87ad173dddc6426b79685e2f3d1ab17f5e348fe0`.

Für die Abnahme eines bestimmten Sprachagenten stehen ein Anruf mit hörbarer Antwort und ein Rückruf über dessen eigenes n8n-Testkonto aus. Der [Mac-Einstieg](voice-builder-profil.md) beschreibt Anmeldung, Start und Selbsttest auf dem eigenen Rechner.
