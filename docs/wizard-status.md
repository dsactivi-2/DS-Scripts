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
Der separate Agenten-Hub für Ticket-Triage, Coding, Review und Dokumentation liegt
im Workspace unter agent-workflows (lokaler Tag v1). Die Dinko-PRs zur CI und
Dokumentpflege sind eigene Vorhaben. Ein accountweiter Rollout ist offen.
