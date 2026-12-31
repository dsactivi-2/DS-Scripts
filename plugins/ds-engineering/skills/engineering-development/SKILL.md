---
name: engineering-development
description: Use when writing or verifying Python automation, shell scripts, GitHub workflows, and development changes.
---

Ermittle im Zielprojekt den normalen Einstiegspunkt, seine Aufrufer, die unterstützten Versionen und vorhandene Testbefehle. Lies die Agentenanleitung unter ../../agents/engineering.md. Für eine Fehlerkorrektur mit einem kleinen Fall beginnen, der den beobachteten Fehler zeigt.

1. Die Eingaben und das erwartete Ergebnis als Test formulieren. Bei einem wiederkehrenden Job außerdem den zweiten Lauf und einen Abbruch zwischen zwei Schreibvorgängen testen.
2. Fachlogik von CLI, Netzwerk und Speicherung trennen. Für Subprozesse Argumentlisten verwenden. Temporäre Ergebnisse erst nach erfolgreicher Prüfung veröffentlichen. Bei einem Abbruch einen aussagekräftigen Fehlerstatus zurückgeben.
3. Bei CI Trigger, Basisbranch, Berechtigungen und externe Actions lesen. Drittanbieter-Actions an vollständige Commit-IDs binden. Freitext aus PRs als Daten behandeln. Tests vom Deployment trennen.
4. Im Plugin liegt ../../tools/engineering.py. Mit Python 3.11+ dessen Befehl `verify` und den Zielordner als Argument aufrufen. Er kontrolliert die Syntax von eingecheckten Python-, Shell-, JavaScript-, TOML- und JSON-Dateien. Anschließend die vorhandenen Projekttests und den normalen CLI-Einstieg ausführen. Workflow-YAML mit dem Validator des Projekts prüfen und den tatsächlichen GitHub-Check am geprüften Commit nachlesen.
5. Geänderte Dateien, Fehlerfälle, Testergebnisse und ausstehende externe Prüfungen dokumentieren. Betriebswissen steht unter ../../knowledge/betrieb.md.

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
