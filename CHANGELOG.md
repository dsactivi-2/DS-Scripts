# Changelog

## Engineering 1.1.5

Die Projektplanung erhält geschützte und schmale Leerzeichen im Interview, in übernommenen Antworten und in den erzeugten Dateien. Die Plugin-Prüfung untersucht jedes Manifest vor dem Versionsvergleich. Ungültige JSON-Strukturen, falsche Pflichtfeldtypen und leere Werte ergeben eine Diagnose mit Dateipfad. [Prüfbelege auf dem Wizard-Branch](docs/pruefung-pr5.md)

## DevOps 1.0.5

Die Clusterprüfung kontrolliert vor dem privilegierten kubeadm-Aufruf Eigentümer und Rechte der ausführbaren Datei und ihrer Verzeichnisse. Validierung, Trockenlauf und Einrichtung verwenden denselben aufgelösten Pfad. K3s akzeptiert für weitere Control Planes und Worker sowohl `token-file` als auch `token`. Die Diagnose enthält keine Tokenwerte. [Prüfbelege zu PR 5](docs/pruefung-pr5.md)

## Wizards 1.3.2, Engineering 1.1.4 und DevOps 1.0.4

Die Cluster-Vorschau validiert die Knotenrolle für K3s und kubeadm. Sie beendet sich mit einer Diagnose, wenn die Konfiguration fehlt. Für eine reine Befehlsvorschau ist `--plan` vorgesehen. Bei der Einrichtung prüft der Assistent die Herkunft des Binärpfads und die Zugriffsrechte aller geladenen K3s-Dateien. Der Host-Assistent kontrolliert fail2ban am Ziel und nimmt eine verworfene Regel vor dem Dienststart zurück.

Der Repo-Wizard übernimmt identische Kit-Dateien aus dem Quellrepository. Die Workflowprüfung erhält die ursprünglichen Dateinamenbytes. Die Plugin-Prüfung liest YAML mit zitierten Namen und optionaler UTF-8-Bytereihenfolgemarke. Der LiveKit-Worker führt den Anruf bei einem Ladefehler des optionalen Gesprächsprofils mit den Grundanweisungen fort.

## Wizards 1.3.1, Engineering 1.1.3 und DevOps 1.0.3

Die Sprachvorlage baut mit Python 3.13. Der Agenten-Wizard erkennt eine fehlende Wheel-Kopieranweisung. Bei beschädigten optionalen Rollen- oder Profildaten protokolliert der Worker einen Hinweis und verwendet die Grundanweisungen des Agenten. Der Repo-Wizard installiert alle fünf Vorlagendateien bytegenau aus dem festgelegten Git-Commit und prüft den Kit-Stand vor der Wiederaufnahme.

Die Workflowprüfung erfasst aus Unterordnern dasselbe Repository und ignoriert Leerzeilen im Vorlagenindex. Die Projektplanung akzeptiert Menünummern in JSON. Engineering und Inventarabgleich lesen deutsche Texte in UTF-8. Die K3s-Prüfung wertet YAML und Ergänzungsdateien aus und vergleicht den installierten Release-Tag. Restic übernimmt relative SQLite-Quellen vom Startverzeichnis. Der Host-Assistent validiert fail2ban-Regeln vor der Installation.

## [Unreleased]

### Added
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
