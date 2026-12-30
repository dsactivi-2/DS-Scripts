# Übergabe: Repo- und Agenten-Wizards

## Vorhanden und geprüft

- DS-Scripts enthält das deutsche [Startmenü](wizard.md), den [GitHub-Wizard](repo-wizard.md) und den [LiveKit-Wizard](agent-wizard.md).
- Der Repo-Wizard richtet neue private Repositorys mit Projekt-Testbefehl und main-Ruleset ein. Er liest fest versionierte Vorlagen aus [my_workflows, PR 4](https://github.com/dsactivi-2/my_workflows/pull/4).
- Der Agenten-Wizard unterstützt neue und abgeleitete Profile, Moduländerungen,
  Wissenswechsel, versionierte Builds, Web-Login über die Anbieter-CLIs sowie
  explizite Bereitstellung und Statusabfrage für ein gewähltes LiveKit-Cloud-Projekt.
- Vier lokale Wizard-Tests und vier isolierte Tests der PR-Fehlerbehandlung bestanden.
  Beide GitHub-Workflowvorlagen wurden gegen das Workflow-Schema validiert.
  Zwei Beispielprofile, Bearbeiten, Build, Deploy-Vorschau und die Konstruktion einer
  LiveKit-AgentSession wurden lokal mit synthetischen Daten geprüft.
- Die einzelnen Schritte und Fehler sind im lokalen Ereignisprotokoll nachvollziehbar.
  Format-Commit, erneuter Lauf und Schließen sind im isolierten Test verifiziert.

## Für die Betriebsfreigabe offen

1. Ein ausdrücklich benanntes privates Pilot-Repository mit einem dafür berechtigten
   GitHub-Konto erzeugen. Den Pflichtcheck und das Ruleset auf GitHub verifizieren.
2. Einen Staging-PR mit Formatfehler und einen mit fehlerhaftem Fachtest durchlaufen
   lassen. Bot-Token, Berechtigungen, Rerun, Schließen und Wiederöffnen überprüfen.
3. LiveKit-Zielprojekt, Stimme und Modellzugang auswählen. Build in Staging deployen
   und ein Testgespräch inklusive Verbindung, Antwort, Audio und Abschluss prüfen.
4. Einen selbst gehosteten Server erst nach Festlegung von Ziel, DNS, TLS, Netzwerk,
   Betriebsüberwachung und Wiederherstellungsweg provisionieren.

Die neuen Wizards wurden ohne Änderung bestehender Produktionsagenten entwickelt.

## Gesicherte Quellen für die nächste Sitzung

- [Agenten-Inventar und Bedienung](https://github.com/dsactivi-2/my_workflows/blob/hub-v1/HUB.md) und [Aufrufvorlage für Projekte](https://github.com/dsactivi-2/my_workflows/blob/hub-v1/examples/pull-request.yml) liegen unter dem veröffentlichten Git-Tag `hub-v1`. Für die Übernahme auf main besteht [PR 5](https://github.com/dsactivi-2/my_workflows/pull/5); dort gilt der Pflichtcheck „Prüfungen (Mac)“.
- [Wizards und Startmenü](wizard.md) liegen auf main in DS-Scripts. Start im Projektordner: `python3 automation/wizard.py`.
- Die ZIP-Pakete und SHA-256-Prüfsummen zum Herunterladen liegen im [Downloadordner](https://github.com/dsactivi-2/DS-Scripts/tree/main/downloads).
- Die projektspezifischen Änderungen sind separat gesichert: [Renovate #20](https://github.com/dsactivi-2/Dinko_pet_13_hormoni/pull/20), [CI und Ruleset #21](https://github.com/dsactivi-2/Dinko_pet_13_hormoni/pull/21) sowie [Dokumentpflege, Ablaufberichte und Simulation #22](https://github.com/dsactivi-2/Dinko_pet_13_hormoni/pull/22).
- Nächster Arbeitsschritt nach der Kontextkomprimierung: Pflichtchecks von PR 5 ansehen, danach ein Pilot-Repository und ein LiveKit-Stagingziel benennen. Der weitere Plan für Ticketfreigabe, automatische Agentenzuteilung, Merge und Betrieb steht im Hub-Inventar unter „Ausbau bis zum Betrieb“.
