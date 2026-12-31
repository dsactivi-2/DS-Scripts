# Engineering-Agent 1.1.5

Das Plugin unter `plugins/ds-engineering` enthält den Agenten, fünf aufgabenbezogene Skills, das Python-Werkzeug und eine Betriebsreferenz. Der Agent erstellt und prüft Code anhand der vorhandenen Projektregeln. Das Werkzeug funktioniert zusätzlich direkt aus der Shell.

## Nutzung

Im DS-Scripts-Checkout mit Python 3.11 oder neuer starten. Für die Syntaxprüfung werden Git und je nach Dateityp Bash und Node.js benötigt.

```bash
python3 plugins/ds-engineering/tools/engineering.py --help
python3 plugins/ds-engineering/tools/engineering.py plugin plugins/ds-engineering
python3 plugins/ds-engineering/tools/engineering.py verify .
python3 plugins/ds-engineering/tools/engineering.py preflight
```

Die Plugin-Prüfung erwartet in jedem Manifest ein JSON-Objekt mit nichtleeren Textwerten für `name`, `description` und `version`. Bei fehlerhaften Feldtypen nennt sie Datei und Feld. Sie liest beide `plugin.json`-Dateien und die `SKILL.md`-Anleitungen in UTF-8, auch in einer Shell mit der Spracheinstellung `LC_ALL=C`. Für das YAML am Anfang der Skilldatei benötigt der Unterbefehl `plugin` PyYAML 6 (Ubuntu: `python3-yaml`). Er unterstützt eine UTF-8-Bytereihenfolgemarke, zitierte Namen und mehrzeilige Beschreibungen einschließlich der Blockschreibweisen `|` und `>`.

Für Claude Code lässt sich der lokale Client mit `claude --plugin-dir ./plugins/ds-engineering` starten. Für Codex stehen die fünf Skills über das Plugin im lokalen Marketplace des Repositorys bereit. Der Skill engineering-development deckt Python, Shell, Workflows und Entwicklung ab, engineering-server begleitet Einrichtung und Betrieb und engineering-plugin unterstützt die Pflege weiterer Plugins. In Claude Code steht zusätzlich der Agent unter agents/engineering.md bereit.

Codex-Plugin vom lokalen Checkout aus registrieren und installieren:

```bash
codex plugin marketplace add .
codex plugin add ds-engineering@ds-wizards-catalog
```

Beispielauftrag für den Agenten: „Prüfe diesen Checkout, zeige mir, welcher Test den normalen Skripteinstieg abdeckt, und ergänze einen Test für einen zweiten Lauf mit denselben Eingaben.“

## Dienstkonfiguration ausprobieren

Der folgende Aufruf erzeugt für das aktuelle Verzeichnis eine gültige systemd-Benutzereinheit auf der Standardausgabe. Das Python-Kommando ist ein kurz laufender Testprozess. Für den späteren Dienst seine tatsächliche Kommandozeile als Argumente übergeben. Der Generator prüft Verzeichnis und ausführbare Datei.

```bash
python3 plugins/ds-engineering/tools/engineering.py unit --directory "$PWD" -- "$(command -v python3)" -V
```

Die Werkzeuge lesen lokal und beenden sich bei Erfolg mit Status 0. Eine fehlerhafte Datei, unvollständige Eingabe oder ein fehlendes Werkzeug führt zu einer Diagnose und einem Fehlerstatus. Die Server-Bestandsaufnahme erfasst Plattform, Plattenplatz und Werkzeugverfügbarkeit. Der Betrieb eines echten Servers erfordert den Auftrag und Zugriff für diesen konkreten Server. Installations-, Prüf- und Rücknahmeschritte stehen im [Betriebswissen](../plugins/ds-engineering/knowledge/betrieb.md).

Mit engineering-init besprichst du eine neue Idee. engineering-init-update begleitet spätere Änderungen. [Bedienung des Planungswerkzeugs](projektplanung.md)
