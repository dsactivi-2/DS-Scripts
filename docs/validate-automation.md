# Automatisierungsprüfung ab Version 1.1

Du kannst das Skript auch aus einem Unterordner deines Git-Arbeitsbaums starten. Es prüft immer dessen vollständigen Git-Index und gibt Dateinamen mit ihrer ursprünglichen Bytefolge an die Prüfwerkzeuge weiter. In `scripts/workflow-templates.txt` steht je Zeile ein Pfad relativ zur Wurzel. Leerzeilen und umgebende Leerzeichen werden übersprungen.

In einer Python-3.13-Umgebung die Prüfpakete mit `python -m pip install -r scripts/requirements.txt` installieren. Dann `python scripts/validate_automation.py` im Projektordner starten. Schemafehler in Workflows und Composite Actions, Python-Namens- und Syntaxfehler sowie Sicherheitsbefunde in aktiven Workflows oder Actions beenden den Lauf mit Fehlermeldung. Die Prüfung arbeitet lokal ohne GitHub-Anmeldung. Toolversionen stehen in scripts/requirements.txt.

Für gespeicherte Workflow-Vorlagen erscheinen Sicherheitsbefunde ebenfalls im Protokoll. Vor Übernahme einer Vorlage prüft `python scripts/validate_automation.py --templates-strict` zusätzlich das gesamte Vorlageninventar mit Fehlerstatus. Die Prüfung auf GitHub zeigt den fehlgeschlagenen Schritt im Reiter Checks. Im Inventar-Job erzeugen zwei Durchläufe hintereinander einen überprüfbaren, stabilen Stand.
