# AGENTS.md – DS-Scripts

Verbindliche Arbeitsregeln für Coding-Agents in diesem Repository.

## Ziel des Repos

`DS-Scripts` ist Denis’ zentrale Sammlung für eigene Skripte, Userscripts und Automatisierungen. Alles soll an einem Ort liegen, versioniert, auf GitHub gesichert und verständlich dokumentiert sein.

## Grundregeln

- **Sprache:** Deutsch in Doku und Erklärungen; Code-Bezeichner und Commit-Typen englisch.
- **Ein Skript pro Datei** mit sprechendem Namen und passendem Unterordner (`userscripts/`, später z. B. `shell/`, `python/`, `automation/`).
- **Doku ist Pflicht:** Jedes Skript braucht eine eigene Seite unter `docs/` mit:
  - Zweck und was es tut
  - Installation/Voraussetzungen
  - Bedienung/Beispiele
  - Grenzen, Risiken, Rücknahme
  - Stand/Version
- **README aktualisieren:** neue Skripte in der Tabelle in `README.md` eintragen.
- **Keine Secrets:** keine Tokens, Passwörter, API-Keys, `.env`-Werte, privaten Schlüssel oder echten personenbezogenen Daten im Repo. Nur Platzhalter wie `<TOKEN>` verwenden.
- **Keine destruktiven Annahmen:** Skripte, die löschen, deployen, pushen oder veröffentlichen, müssen das ausdrücklich sagen und eine Bestätigung/Trockenlauf-Möglichkeit haben.
- **Fremde Abhängigkeiten:** nur mit Begründung; bevorzugt Standardbibliothek bzw. ohnehin vorhandene Werkzeuge.
- **Bestehende Skripte nicht still überschreiben:** Änderungen nachvollziehbar committen; Breaking Changes in `CHANGELOG.md` nennen.
- **Offene Fragen zuerst klären:** bei unklarem Umfang oder Verhalten fragen, bevor umgesetzt wird.

## Arbeitsablauf

1. Prüfen, ob das Skript schon existiert und wohin es gehört.
2. Skript anlegen/ändern, Doku unter `docs/` anlegen/ändern, `README.md` und `CHANGELOG.md` nachziehen.
3. Test/Syntaxprüfung ausführen (z. B. `node --check` bei Userscripts/JavaScript, `bash -n` bei Shell-Skripten).
4. Commit im Format `<type>: <kurze Beschreibung>` (z. B. `feat: neues Userscript ...`, `fix: ...`, `docs: ...`).
5. Auf `main` pushen (kein Force-Push).

## Sicherheit

- Keine Zugangsdaten ausgeben oder committen.
- Userscripte laufen im Browser mit Zugriff auf Seiteninhalte; Berechtigungen (`@match`, `@grant`) so klein wie möglich halten.
- Netzwerkaufrufe und DOM-Änderungen nur, soweit für den Zweck nötig.

## Projektprüfung

Vor dem Merge `bash plugins/ds-wizards/scripts/check.sh` ausführen. Voraussetzungen und Plugin-Bedienung stehen in [Projektprüfung](docs/projektpruefung.md). Bestehende Versionsarchive erhalten.

## Voice Agent Builder

Für das Entwicklungsprofil gelten die [Builder-Instruktionen](plugins/ds-agent-builder/AGENTS.md). Bei einer ECC-Aktualisierung den Commit und das Release vergleichen, die betroffenen lokalen Prüfwerkzeuge ausführen und das entpackte Profil testen. Fähigkeiten, Entscheidungen und nächste Abnahmeschritte stehen beim [Builder](plugins/ds-agent-builder/ISSUES.md).

<!-- repo-inventar:start -->
## Inventar aus Git

- `.github/workflows/inventory.yml`
- `.github/workflows/project-verification.yml`
- `automation/agent_wizard.py`
- `automation/profile_import.py`
- `automation/repo_wizard.py`
- `automation/voice_template/Dockerfile`
- `automation/voice_template/agent.py`
- `automation/voice_template/requirements.txt`
- `automation/voice_template/voice_runtime/__init__.py`
- `automation/voice_template/voice_runtime/callback.py`
- `automation/voice_template/voice_runtime/factory.py`
- `automation/voice_template/voice_runtime/knowledge.py`
- `automation/voice_template/voice_runtime/language.py`
- `automation/voice_template/voice_runtime/lifecycle.py`
- `automation/voice_template/voice_runtime/lookup.py`
- `automation/voice_template/voice_runtime/models.py`
- `automation/voice_template/voice_runtime/prompts.py`
- `automation/voice_template/voice_runtime/state.py`
- `automation/voice_template/voice_runtime/tools.py`
- `automation/wizard.py`
- `automation/wizard_common.py`
- `plugins/ds-agent-builder/.claude-plugin/plugin.json`
- `plugins/ds-agent-builder/.codex-plugin/plugin.json`
- `plugins/ds-agent-builder/knowledge/memory.md`
- `plugins/ds-agent-builder/oberflaeche/ansicht.js`
- `plugins/ds-agent-builder/shell/voice-builder.sh`
- `plugins/ds-agent-builder/skills/agent-builder/SKILL.md`
- `plugins/ds-agent-builder/skills/dinko-umbau/SKILL.md`
- `plugins/ds-agent-builder/skills/gespraechslage/SKILL.md`
- `plugins/ds-agent-builder/skills/gespraechstraining/SKILL.md`
- `plugins/ds-agent-builder/skills/mcp-pruefung/SKILL.md`
- `plugins/ds-agent-builder/skills/modul-regression/SKILL.md`
- `plugins/ds-agent-builder/skills/sprachkosten/SKILL.md`
- `plugins/ds-agent-builder/skills/voice-architektur/SKILL.md`
- `plugins/ds-agent-builder/skills/werkzeugvertrag/SKILL.md`
- `plugins/ds-agent-builder/tools/builder.py`
- `plugins/ds-agent-builder/tools/connectors.py`
- `plugins/ds-agent-builder/tools/gespraechstraining.py`
- `plugins/ds-agent-builder/tools/mcp_pruefung.py`
- `plugins/ds-agent-builder/tools/modulpruefung.py`
- `plugins/ds-agent-builder/tools/sprachkosten.py`
- `plugins/ds-agent-builder/tools/template_source.py`
- `plugins/ds-agent-builder/tools/voice_builder.py`
- `plugins/ds-agent-builder/tools/wissenstest.py`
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
- `plugins/ds-devops/tools/cluster_config.py`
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
- `scripts/compare_ecc_plugin.py`
- `scripts/package_voice_builder.py`
- `scripts/requirements.txt`
- `scripts/sync_repo.py`
- `scripts/validate_automation.py`
- `tests/test_agent_builder.py`
- `tests/test_browser_build.py`
- `tests/test_builder_connectors.py`
- `tests/test_builder_mcp_pruefung.py`
- `tests/test_builder_modulpruefung.py`
- `tests/test_builder_sprachkosten.py`
- `tests/test_devops.py`
- `tests/test_ecc_comparison.py`
- `tests/test_engineering_tools.py`
- `tests/test_gespraechstraining.py`
- `tests/test_inventory.py`
- `tests/test_livekit_runtime.py`
- `tests/test_portable_voice_builder.py`
- `tests/test_project_plan.py`
- `tests/test_review_regressions.py`
- `tests/test_voice_callback.py`
- `tests/test_wizards.py`
- `tests/test_workflow_selection.py`
- `userscripts/github-oc-autocomplete.user.js`
<!-- repo-inventar:ende -->
