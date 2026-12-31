# Projektprüfung für DS-Scripts

Plugin-Version 1.3.2. Jede erfolgreiche Prüfung auf main speichert den eingecheckten Quellstand als ZIP mit vollständiger Git-Commit-ID und SHA-256-Prüfsumme. Download unter GitHub → Actions → Projektprüfung → Artifacts, solange die Aufbewahrungsfrist läuft. Jeder Git-Commit bleibt als eigener Stand adressierbar.

## Lokal ausführen

Benötigt werden Git, Bash und Python 3.13. Befehle im Projektverzeichnis ausführen.

```bash
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install PyYAML==6.0.5 -r automation/voice_template/requirements.txt automation/voice_template/voice_hormones-0.3.1-py3-none-any.whl
bash plugins/ds-wizards/scripts/check.sh
```

Der GitHub-Job **Browseransicht unter Windows bauen** installiert die Frontend-Abhängigkeiten aus dem Lockfile, startet `npm run build` über `cmd.exe` und vergleicht die erzeugte Datei mit der Git-Version. Ein Test prüft die tatsächlich eingebundenen React-Module. Lokal läuft derselbe Test nach `npm ci --ignore-scripts` im Ordner `plugins/ds-agent-builder/oberflaeche` mit `python -m unittest discover -s tests -p test_browser_build.py -v` im Repository-Stamm.

Erzeugte LiveKit-Agenten und Wizard-Funktionen prüfen. Ein Fehler beendet den Befehl mit dem Fehlercode und der Ausgabe des betroffenen Werkzeugs. Temporäre Testprojekte werden verworfen. Die Prüfung löst keinen Deploy aus.

Die Prüfeingaben und erwarteten Ergebnisse der Korrekturen auf dem Wizard-Branch stehen im [Prüfbericht zu PR 5](pruefung-pr5.md).

## Agenten

Der Skill steht unter `plugins/ds-wizards/skills/ds-wizards/SKILL.md`. Codex- und Claude-Plugin-Manifeste liegen im selben Plugin-Verzeichnis. Für Claude Code lokal mit `claude --plugin-dir ./plugins/ds-wizards` starten. Für die direkte Ausführung des Shell-Befehls genügt der Checkout.

## Pflichtcheck auf GitHub

Nach dem ersten erfolgreichen Actions-Lauf kann ein Repository-Administrator unter Settings → Rules → Rulesets die Datei `automation/rulesets/livekit.json` als zusätzliche Branch-Regel importieren. Sie verlangt für main einen aktuellen Branch und die grünen Checks „LiveKit-Kompatibilität“, „Docker-Vorlage bauen“ und „Workflow-Sicherheit, Schema und Code“ von GitHub Actions. Bestehende Regeln bleiben separat bestehen.

Der Test erzeugt einen Agenten, lädt das Silero-Modell und erstellt die LiveKit-Sitzung. Die Verbindung zum Raum und die Begrüßung werden simuliert. Eine echte Telefonverbindung, Audiodaten und nachgelagerte Dienste benötigen einen separaten Integrationstest.

Version 1.1.0 benötigt zusätzlich Node.js und sha256sum. Die Prüfung kontrolliert JavaScript-, Python- und Bash-Syntax, JSON, die ZIP-Prüfsummen sowie den Planungsmodus des Repo-Wizards. GitHub baut zusätzlich das Docker-Image mit einem Testprofil. Renovate überwacht mit seiner GitHub-App unter anderem GitHub Actions, Docker-Basisimages und Python-Pakete.

[Workflow-Sicherheit und Schema](validate-automation.md) · [Inventarabgleich](sync-repo.md)
