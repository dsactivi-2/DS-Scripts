---
name: gespraechslage
description: Gesprächssteuerung mit voice-hormones planen, einbauen und getrennt von Kundenwissen testen.
---

Lies im lokalen voice-hormones-Checkout docs/PROFIL.md, docs/EINBAU.md und docs/ADAPTER.md. Im Schwesterrepo voice-hormones-berater vertiefen die Skills voice-hormones-dosierung, voice-hormones-profil, voice-hormones-anweisungen und voice-hormones-einbau die Auswahl, Schwellen, Texte und Adapter. Der mit DS-Scripts ausgelieferte Wizard enthält das Wheel 0.3.1. Vergleiche den Paketstand vor jeder Übernahme.

Die fünf technischen Zustandswerte cortisol, dopamin, oxytocin, adrenalin und gaba steuern über Grundwerte, Lagen-Deltas, Abklingen, geordnete Regeln und kurze Anweisungen das Gespräch. Sie beschreiben das Verhalten der Software. Leite daraus keine Diagnose oder körperliche Messung ab. Beginne ausgeschaltet, teste ein passendes Referenzprofil und ändere pro Vergleich nur einen Mechanismus. Kopiere Profile vor Änderungen. Prüfe „endgültiges Nein“, schlechte Nachricht, Zeitdruck, Erholung nach Ärger und frischen Zustand beim nächsten Anruf. Speichere diese Werte standardmäßig nur in der jeweiligen Sitzung.

Der vorhandene Wizard baut eine STT–LLM–TTS-Kaskade und unterstützt aus, verkauf, support, recruiting und individuell. Individuelle deutschsprachige TOML-Dateien brauchen die Profilvalidierung des Wheels. Dinkos native Realtime-Strecke ist ein eigener Integrationspfad: ermittle Modell, Adapter, Delegation und Audio-Unterbrechungen am konkreten Einstieg. Der Kaskadentest ersetzt keinen Hörtest.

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
