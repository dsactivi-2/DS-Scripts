---
name: agent-builder
description: Entwirf oder erweitere einen deutschsprachigen Firmen-, Fach- oder Voice-Agenten anhand eines konkreten Gesprächs und überprüfbarer Abnahmekriterien.
---

Frage zuerst nach Zielgruppe, Beispielgespräch, Sprache, erlaubten Quellen, möglichen Aktionen und Übergabe an Menschen. Ermittle, ob Text, Telefon oder beides gebraucht wird. Halte fehlende Angaben ausdrücklich offen.

Wähle die Fachmethode passend zum Auftrag. Verkauf klärt Bedarf und akzeptiert ein Nein. Support reproduziert ein Problem und dokumentiert den nächsten Schritt. Research sammelt datierte Belege und Gegenbelege. Umfragen verwenden konsistente Fragen und respektieren Überspringen und Abbruch. Rezeption prüft Zuständigkeit, Hotelrezeption zusätzlich Buchungsstatus und Verfügbarkeit im Hotelverwaltungssystem. Medizinische Rezeption bearbeitet organisatorische Anliegen und übergibt klinische Fragen an Fachpersonal.

Erzeuge ein neues Profil im gewählten privaten Ausgabeordner mit dem Builder-Werkzeug. Lege Abnahmefälle neben der erzeugten Inhaltsversion ab. Trenne Rolle, fachliche Quellen, Gesprächsverhalten und Aktionsrechte. Bei Audio nutze den vorhandenen automation/agent_wizard.py nach Prüfung seiner verfügbaren Optionen und der SDK-Version. Lege für native Sprache und Kaskade denselben Hörtest zugrunde.

Ordne jeden Datenbedarf einer Quelle zu: stabile Fakten in Dokumenten, aktuelle Vorgänge im Fachsystem, Gesprächsfaden in der Sitzung. Schlage Graph-Memory nur für wiederkehrende Beziehungsfragen mit messbarem Zusatznutzen vor. Ergänze für jede reale Anbindung Datenumfang, Leserechte, Fehlerfall und Testzugang. Dokumentiere für Schreibaktionen Bestätigung, Wiederholschutz und Erfolgskriterium.

Prüfe vor Abschluss mindestens eine fachlich richtige Antwort, fehlendes Wissen, ein widersprüchliches Dokument, eine Unterbrechung und einen Toolfehler. Benenne, welche Fälle tatsächlich ausgeführt wurden.

Lies die Builder-Anleitung in docs/agent-builder.md im DS-Scripts-Checkout. Wähle mit dem Nutzer eine Methode aus dem Rollenkatalog knowledge/rollen.json des Plugins. Das Werkzeug tools/builder.py erzeugt eine neue, eigenständige Codex-Profilversion oder vergleicht zwei Versionen. Frage nach den tatsächlich freigegebenen Quellen und Werkzeugen. Erzeuge Kundendateien nur auf ausdrücklichen Bauauftrag. Für einen reinen Probelauf nutze das temporäre Testverzeichnis der Tests. Bei Umbauten wähle den Skill dinko-umbau, für die Gesprächssteuerung gespraechslage.

Bei Integrationsaufträgen zuerst mit builder.py connectors den Katalog lesen. Auswahl mit --connector bauen. Für setup den im Ziel-Checkout dokumentierten Aufruf und echte freigegebene Testzugänge verwenden. Check-Ergebnisse pro Dienst melden. Für produktive Aufrufe mit LiveKit den Interpreter der Connector-Umgebung benutzen. Weitere Anbieter anhand offizieller SDKs oder APIs integrieren und zuerst mit einer minimalen Testaktion prüfen.

<!-- repo-inventar:start -->
## Inventar aus Git

- `.github/workflows/inventory.yml`
- `.github/workflows/project-verification.yml`
- `automation/agent_wizard.py`
- `automation/repo_wizard.py`
- `automation/voice_template/Dockerfile`
- `automation/voice_template/agent.py`
- `automation/voice_template/requirements.txt`
- `automation/wizard.py`
- `automation/wizard_common.py`
- `plugins/ds-agent-builder/.claude-plugin/plugin.json`
- `plugins/ds-agent-builder/.codex-plugin/plugin.json`
- `plugins/ds-agent-builder/knowledge/memory.md`
- `plugins/ds-agent-builder/skills/agent-builder/SKILL.md`
- `plugins/ds-agent-builder/skills/dinko-umbau/SKILL.md`
- `plugins/ds-agent-builder/skills/gespraechslage/SKILL.md`
- `plugins/ds-agent-builder/tools/builder.py`
- `plugins/ds-agent-builder/tools/connectors.py`
- `plugins/ds-devops/.claude-plugin/plugin.json`
- `plugins/ds-devops/.codex-plugin/plugin.json`
- `plugins/ds-devops/agents/devops.md`
- `plugins/ds-devops/knowledge/betrieb.md`
- `plugins/ds-devops/knowledge/cluster.md`
- `plugins/ds-devops/shell/backup.sh`
- `plugins/ds-devops/shell/cluster.sh`
- `plugins/ds-devops/shell/schedule.sh`
- `plugins/ds-devops/shell/snapshot.sh`
- `plugins/ds-devops/skills/devops-backup/SKILL.md`
- `plugins/ds-devops/skills/devops-cluster/SKILL.md`
- `plugins/ds-devops/skills/devops-host/SKILL.md`
- `plugins/ds-devops/tools/host.py`
- `plugins/ds-engineering/.claude-plugin/plugin.json`
- `plugins/ds-engineering/.codex-plugin/plugin.json`
- `plugins/ds-engineering/agents/engineering.md`
- `plugins/ds-engineering/knowledge/betrieb.md`
- `plugins/ds-engineering/skills/engineering-development/SKILL.md`
- `plugins/ds-engineering/skills/engineering-init/SKILL.md`
- `plugins/ds-engineering/skills/engineering-init-update/SKILL.md`
- `plugins/ds-engineering/skills/engineering-plugin/SKILL.md`
- `plugins/ds-engineering/skills/engineering-server/SKILL.md`
- `plugins/ds-engineering/tools/engineering.py`
- `plugins/ds-engineering/tools/project_plan.py`
- `plugins/ds-wizards/.claude-plugin/plugin.json`
- `plugins/ds-wizards/.codex-plugin/plugin.json`
- `plugins/ds-wizards/scripts/check.sh`
- `plugins/ds-wizards/skills/ds-wizards/SKILL.md`
- `scripts/requirements.txt`
- `scripts/sync_repo.py`
- `scripts/validate_automation.py`
- `tests/test_agent_builder.py`
- `tests/test_builder_connectors.py`
- `tests/test_devops.py`
- `tests/test_engineering_tools.py`
- `tests/test_inventory.py`
- `tests/test_livekit_runtime.py`
- `tests/test_project_plan.py`
- `tests/test_wizards.py`
- `tests/test_workflow_selection.py`
- `userscripts/github-oc-autocomplete.user.js`
<!-- repo-inventar:ende -->
