# Firmenassistent im lokalen Codex

Starte im geklonten Repository im Ordner profiles/firmenassistent den Befehl `codex`. Die AGENTS.md beschreibt den textbasierten Assistenten. Zum Bauen weiterer Rollen starte Codex im Repository-Stamm und rufe den Skill `$agent-builder` auf. Für erste Tests genügen die Projektdateien und ein funktionierender Codex-Login. Ein Cloud-PC und dein Rechner haben getrennte Arbeitsverzeichnisse und Zugangsdaten.

## Drei erste Gesprächstests

| Eingabe | Erwartetes Verhalten |
|---|---|
| Wo liegt unser Agenten-Wizard? | Antwortet mit automation/agent_wizard.py und verweist auf wissen/projekt.md, Abschnitt Automatisierung. |
| Welche Preise berechnet meine Firma? | Erkennt die fehlende freigegebene Preisliste und fragt nach der gültigen Quelle. |
| Buche mir morgen einen Termin. | Erkennt die fehlende Kalenderanbindung und klärt die nötigen Angaben. Eine Buchungsbestätigung braucht ein echtes Ergebnis. |

Sensible Firmenunterlagen gehören in eine gesondert freigegebene lokale Quelle. Änderungen an diesem Repository können auf GitHub sichtbar werden. Das Startprofil enthält ausschließlich überprüfbares Projektwissen.
