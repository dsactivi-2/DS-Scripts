---
name: dinko-umbau
description: Dinkos bestehenden LiveKit-Agenten für einen anderen Use Case analysieren, kopieren, anpassen und gegen den Originalfall testen.
---

Fordere lokalen Repo-Pfad, neuen Use Case, Sprache, unverzichtbare Aktionen und zwei Beispielgespräche an. Beginne lesend mit git status und git rev-parse HEAD. Unterscheide dinko_v2_livekit.py und dinko_kampagne_livekit.py. Ermittle beim gewählten Einstieg die importierten Module, AgentSession, Modell, Sprache, Prompt, Kampagnenzustand, Abschlussaktion und externe Tools. In dinko_kampagne/ liegen u. a. prompts.py, dialog.py, hormones.toml, airtable.py und ishod.py. Prüfe ihre tatsächliche Verwendung am gewählten Commit.

Lege eine Zuordnung Quelle → Ziel → Test vor. Entferne Kampagnenannahmen wie Verkaufsabschluss, Kontaktstatus und Pflichtfragen aus der neuen Rolle. Ersetze Produktwissen, Einwilligung, Gesprächsende und Übergabe bewusst. Prüfe eingebettete Begrüßungen, Toolbeschreibungen, Locale und Fallback-Texte auf Reste der Ausgangssprache. Wähle den zum konkreten Modell passenden Hormone-Adapter. Gib keine Ziel-IDs oder Credentials aus der Ausgangskampagne weiter.

Nach dem Bauauftrag in separatem Branch arbeiten. Ausgangstests ausführen, neue Fälle hinzufügen und ausschließlich simulierte Geschäftssysteme bis zur gezielten Freigabe verwenden. Prüfe fachfremde Rückfrage, Korrektur, Gesprächsabbruch, Verbindungsende, doppelte Zustellung und falschen Mandanten. Wiederverwendung erst bestätigen, wenn der neue Test keine Aktionen im ursprünglichen Konto auslöst.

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
