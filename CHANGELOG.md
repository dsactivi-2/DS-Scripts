# Changelog

## Codex Voice Agent Builder 1.3.5

Die Rückrufmigration entkoppelt die kurze Schemaänderung vom Durchlauf über die bestehenden Aufträge. Für den Bau der lokalen React-Ansicht werden die Produktionsoptionen plattformübergreifend übergeben. [Prüfbericht](docs/pruefbericht-voice-builder-1.3.5.md)

## Codex Voice Agent Builder 1.3.4

Die Rückrufmigration akzeptiert die Freigabe für eine umbenannte UUIDv5-Regel als einzelnen Namen. Für mehrere Regeln gilt weiterhin die PostgreSQL-Liste. Der Betreiber erhält bei einer benötigten, fehlerhaften Freigabe einen Hinweis zur Eingabe. [Anleitung](docs/n8n-rueckruf.md)

## Codex Voice Agent Builder 1.3.3

Der Selbsttest erkennt auch `shell`, `console` und Shell-Sitzungen in den Markdown-Beispielen der Skills. Die PostgreSQL-Migration berücksichtigt bereits vorhandene Betreiberregeln für Rückrufkennungen. Die Profilanleitung erklärt, wie du den Kurznamen `voice-builder` im geöffneten Mac-Terminal aktivierst.

## Engineering 1.1.5

Die Projektplanung erhält geschützte und schmale Leerzeichen im Interview, in übernommenen Antworten und in den erzeugten Dateien. Die Plugin-Prüfung untersucht jedes Manifest vor dem Versionsvergleich. Ungültige JSON-Strukturen, falsche Pflichtfeldtypen und leere Werte ergeben eine Diagnose mit Dateipfad. [Prüfbelege auf dem Wizard-Branch](docs/pruefung-pr5.md)

## DevOps 1.0.5

Die Clusterprüfung kontrolliert vor dem privilegierten kubeadm-Aufruf Eigentümer und Rechte der ausführbaren Datei und ihrer Verzeichnisse. Validierung, Trockenlauf und Einrichtung verwenden denselben aufgelösten Pfad. K3s akzeptiert für weitere Control Planes und Worker sowohl `token-file` als auch `token`. Die Diagnose enthält keine Tokenwerte. [Prüfbelege zu PR 5](docs/pruefung-pr5.md)

## Codex Voice Agent Builder 1.3.2

Die modulare Sprachvorlage übernimmt die geprüften Änderungen des LiveKit-Wizards zur Erstellung und Prüfung von Agentenprojekten. Die Auslieferung enthält die überarbeitete Vorlage auch für die Installation über den Plugin-Katalog.

## Wizards 1.3.2, Engineering 1.1.4 und DevOps 1.0.4

Die Cluster-Vorschau validiert die Knotenrolle für K3s und kubeadm. Sie beendet sich mit einer Diagnose, wenn die Konfiguration fehlt. Für eine reine Befehlsvorschau ist `--plan` vorgesehen. Bei der Einrichtung prüft der Assistent die Herkunft des Binärpfads und die Zugriffsrechte aller geladenen K3s-Dateien. Der Host-Assistent kontrolliert fail2ban am Ziel und nimmt eine verworfene Regel vor dem Dienststart zurück.

Der Repo-Wizard übernimmt identische Kit-Dateien aus dem Quellrepository. Die Workflowprüfung erhält die ursprünglichen Dateinamenbytes. Die Plugin-Prüfung liest YAML mit zitierten Namen und optionaler UTF-8-Bytereihenfolgemarke. Der LiveKit-Worker führt den Anruf bei einem Ladefehler des optionalen Gesprächsprofils mit den Grundanweisungen fort.

## Wizards 1.3.1, Engineering 1.1.3 und DevOps 1.0.3

Die Sprachvorlage baut mit Python 3.13. Der Agenten-Wizard erkennt eine fehlende Wheel-Kopieranweisung. Bei beschädigten optionalen Rollen- oder Profildaten protokolliert der Worker einen Hinweis und verwendet die Grundanweisungen des Agenten. Der Repo-Wizard installiert alle fünf Vorlagendateien bytegenau aus dem festgelegten Git-Commit und prüft den Kit-Stand vor der Wiederaufnahme.

Die Workflowprüfung erfasst aus Unterordnern dasselbe Repository und ignoriert Leerzeilen im Vorlagenindex. Die Projektplanung akzeptiert Menünummern in JSON. Engineering und Inventarabgleich lesen deutsche Texte in UTF-8. Die K3s-Prüfung wertet YAML und Ergänzungsdateien aus und vergleicht den installierten Release-Tag. Restic übernimmt relative SQLite-Quellen vom Startverzeichnis. Der Host-Assistent validiert fail2ban-Regeln vor der Installation.

## Voice Agent Builder 1.3.1 · DS-Scripts PR #9

Der Rückrufadapter unterstützt gültige v4- und v5-Kennungen und erzwingt die Mandantenregeln der Datenbank. Eine Migration aktualisiert vorhandene Installationen. Modulprüfung, Transkripttraining, Skill-Metadaten, Berichtsansicht, Wissensvergleich und Profilpaketierung sind korrigiert. Connector-Profile lesen ihren Quelltext als UTF-8 und respektieren bereits vorhandene Python-Umgebungen. Engineering 1.1.2 prüft UTF-8-Dateien unabhängig von der Systemkodierung. DevOps 1.0.2 verbessert K3s-Versionsprüfung, SQLite-Sicherung und Wiederherstellung der letzten gültigen Fail2ban-Konfiguration. Die Inventarpflege berücksichtigt auch externe Katalogeinträge und meldet fehlerhafte Manifeste vor dem Schreiben.

## Codex Voice Agent Builder 1.3.0

Drei neue Skills prüfen die Folgen von Moduländerungen, die Versionsbindungen von MCP-Konfigurationen und die Kosten pro Gespräch. Der Planer wählt die passenden Fähigkeiten über Umbau, Integration oder Vergleichsauftrag. Der Selbsttest prüft die neun Skills und ihre lokalen Einstiege. Profil, Claude-Anleitung, ADR und Issue-Tracker sind gemeinsam in der ZIP enthalten. Das ECC-Vergleichswerkzeug dokumentiert den konkreten Fork-Commit neben dem Release 2.2.3.

## Codex Voice Agent Builder 1.2.0

Eigenständiges Codex-Profil mit sechs Skills, Shell, reproduzierbarer ZIP und lokaler React-Ansicht. Der spezialisierte Voice-Planer und der gemeinsame Generator für acht Rollen haben eigene Einstiege. Die Sprachvorlage besteht aus austauschbaren Runtime-Modulen mit separatem Zustand pro Anruf. Ein optionaler n8n-Rückruf erhält einen eigenen Vertrag. Synthetische Trainingsfälle, Messungen und ein Wissensvergleich machen Verbesserungen prüfbar. Die ausgewählte ECC-Anleitung stammt aus Version 2.2.3 und liegt mit MIT-Lizenz bei.

## [Unreleased]

### Added
- Agent Builder 1.1.0 erzeugt prüfbare LiveKit-, Grafana- und Airtable-Leseconnectoren.
- Codex Agent_Builder 1.0.0 mit Rollenwahl, versionierten lokalen Profilen und Skills für Dinko und Gesprächslagen.
- Downloadpakete für Agenten-Hub, Workflowvorlagen und Wizards einschließlich Prüfstand und Übergabe.
- Verwaltungsmenü für GitHub-Repositorys und modulare LiveKit-Agenten mit Login, Log, Vorschau, versionierten Builds und expliziter Veröffentlichung.
- GitHub-`/oc`-Autocomplete-Userscript (`userscripts/github-oc-autocomplete.user.js`, Version 1.6.0) mit Doku `docs/github-oc-autocomplete.md` übernommen.
- Projektstruktur, `README.md` und `AGENTS.md` für die zentrale Skript-Sammlung angelegt.

## Prüfplugin 1.0.0

PR-Prüfung für den generierten Sprachagenten und versionierte Quellarchive für geprüfte Hauptbranch-Stände ergänzt.

## Prüfplugin 1.1.0

Inventar-PR nach Änderungen auf main, erweiterte Skript- und Archivprüfungen sowie sieben Tage Mindestalter für Renovate-Updates.

## Engineering-Agent 1.0.0

Drei installierbare Skills, Plugin-Prüfung, lokale Serverinventur, systemd-Generator sowie zusätzliche CI-Prüfungen für Workflow-Schema und Sicherheit.

## Engineering-Agent 1.1.0

Geführte Projektplanung und Updates mit Architekturentscheidungen, lokalem Issue-Tracker und versionierten Planungsständen.

## DevOps-Agent 1.0.0

Entwicklungsplugin für Ubuntu, Restic, Datenbankexporte, Snapshots sowie K3s- und kubeadm-Knoten. Der Repo-Wizard übernimmt den Inventarabgleich für neue Projekte.

## Rollenabhängige Gesprächslage

Der Agenten-Wizard unterstützt die Rollen Verkauf, Support und Recruiting mit voice-hormones 0.3.1. Bestehende Profile ohne Rollenwahl starten wie bisher.

## Wizard 1.3.0

Bestätigte individuelle Gesprächsprofile lassen sich importieren. Repo-Kit auf den zusammengeführten main-Stand aktualisiert, Profile und Pflichtchecks mit den Laufzeitprüfungen abgeglichen.
