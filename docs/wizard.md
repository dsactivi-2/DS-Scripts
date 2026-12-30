# Verwaltungsmenü · Version 1

Mit `python3 automation/wizard.py` aus DS-Scripts starten. Das deutschsprachige
Menü verbindet GitHub- und LiveKit-Anmeldung, Planung, Einrichtung und Deployment.
Planung und externe Änderungen sind eigene Menüpunkte. Fehler werden vom gestarteten
Wizard mit Exitcode weitergegeben und protokolliert. Voraussetzungen, Beispiele und
Rücknahme: [Repo-Wizard](repo-wizard.md) und [Agenten-Wizard](agent-wizard.md).
Das gemeinsame Hilfsmodul automation/wizard_common.py verwaltet Eingabe, externe
Prozesse und das Ereignisprotokoll.
