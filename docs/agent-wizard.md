# Agenten-Wizard · Version 1.3.2

Start unter Linux/macOS mit Python 3.11+: `python3 automation/wizard.py`.
Für Login und Veröffentlichung ist die offizielle LiveKit-CLI (lk) mit Zugriff
auf das benannte LiveKit-Cloud-Projekt erforderlich. Den Projektalias in der CLI
einrichten, dann Menüpunkt LiveKit-Login oder `python3 automation/agent_wizard.py login`
nutzen. Der Wizard führt keine eigene Passwortdatenbank.

## Profile und Builds

„Agent anlegen“ fragt nach Identität, Persona, Anrede, Stil, Produkt, Gesprächsziel,
Stimme, Modellkennungen und einer UTF-8-Wissensdatei. Für eine Variante dieselbe
Vorlagendatei auswählen, eine neue ID vergeben und Module ändern. Bei einem Produktwechsel
ist neues Wissen erforderlich. Nur freigegebene Produktdaten verwenden; der Wissensinhalt
wird in das Modellbriefing und in den Build aufgenommen. `edit` bearbeitet ein
bestehendes Profil und archiviert vor dem Ersetzen eine Build-Fassung. Der Agent
berät. Verkaufsabschluss, Kalenderschreiben und Webhooks benötigen eigene Tools.

Alle Befehle zeigen ihre Optionen über `--help`. Vom gleichen Arbeitsordner aus:
```bash
python3 automation/agent_wizard.py new --id lina
python3 automation/agent_wizard.py check --id lina
python3 automation/agent_wizard.py build --id lina
python3 automation/agent_wizard.py deploy --id lina --project staging
```
Standardablage ist voice-projects/, alternativ --root angeben. Die Build-Kennung
ändert sich mit Profil, Wissen, Agentencode, Dockerfile oder Paketliste. Frühere
Builds bleiben lesbar. check prüft lokale Pflichtfelder und Modellsyntax. Verfügbare
Sprachen, Stimmen und Modellfreischaltung vorab im [Inference-Katalog](https://docs.livekit.io/agents/models/inference/) prüfen.
Der Wizard führt eine fest implementierte Checkliste aus. Die Anbieter-Doku wird
nicht bei jedem Lauf heruntergeladen oder als ausführbare Anleitung interpretiert.

## Bereitstellung und Betrieb

Für die Ausführung --apply ergänzen. Bei der ersten Anlage nutzt der Wizard
lk agent create, später lk agent deploy. Projektbindung und letzter übertragener
Build stehen unter deployments/PROJEKT/ID/. Die Bindung sichern. Nach unklarem
Abbruch während der ersten Anlage verhindert eine Markierung eine erneute
Registrierung. Der Wizard fragt den Agentenstatus ab. Ein Testgespräch mit der
konfigurierten Stimme und ein Staging-Test sind vor einer Produktionsfreigabe nötig.
Für eine Rückkehr einen gespeicherten Build zusammen mit der passenden livekit.toml
in einen separaten Arbeitsordner kopieren und per lk agent deploy erneut bereitstellen.
Für den Betrieb auf einem eigenen Server liegt im Build ein Dockerfile.
Die Provisionierung eines LiveKit-Servers samt DNS/TLS ist ein eigener Auftrag.

Fehler erscheinen mit Ursache und Exitcode im Terminal. Das private Ereignislog
liegt standardmäßig unter ~/.ds-wizard/events.jsonl. Das Entfernen lokaler Builds
beendet keinen bereits bei LiveKit laufenden Agenten.

## Gesprächslage pro Agent

Das Containerimage nutzt Python 3.13 für das mitgelieferte Hormon-Wheel und das Silero-Sprachaktivitätsmodell. Beim Bau einer aktiven Gesprächsrolle prüft der Wizard, ob der Dockerfile das Wheel an der vorgesehenen Stelle kopiert. Bei einem beschädigten Rollenfeld, ungültigem TOML oder einem Ladefehler im optionalen Fachprofil protokolliert der Worker den Rückfall auf die Grundanweisungen. Er verbindet die Sitzung und begrüßt die Person mit dem vorhandenen Produktwissen.

Beim Anlegen oder Bearbeiten mit `--gespraechsrolle verkauf`, `support` oder `recruiting` das deutsche Fachprofil auswählen. Ohne Angabe bleibt bei bestehenden Profilen die bisherige Einstellung erhalten. Mit `aus` entsteht ein Worker ohne Hormon-Tool. Im Interview erscheint die gleiche Auswahl. Die Rolle steuert Hinweise zur Gesprächsführung. Persona, Produktwissen, erlaubte Aktionen und Anrede weiterhin im jeweiligen Agentenprofil festlegen. Support benötigt zusätzlich seine eigenen freigegebenen Problemlösungen oder Eskalationswege. Jeder Anruf startet mit einem eigenen Zustand.

Der Build enthält bei aktivierter Rolle das private Runtime-Wheel 0.3.1 aus dsactivi-2/voice-hormones (8fd13d6). Der Build-Hash schließt die Wheel-Datei ein. Entwicklungsberater und Skills werden nicht in den Worker kopiert.

Ein individuell beratenes deutsches TOML-Profil mit `--hormonprofil DATEI` bei new oder edit übernehmen. Die bereits geprüfte Datei wird in das Agentenprofil kopiert und mit dem Build versioniert. Im Interview „individuell“ wählen. Für die Profilvalidierung das mitgelieferte Wheel in die Wizard-Umgebung installieren. Mit --gespraechsrolle support oder aus wieder zum Standard wechseln.
