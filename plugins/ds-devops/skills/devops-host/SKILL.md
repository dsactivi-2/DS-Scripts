---
name: devops-host
description: Bei Einrichtung oder Härtung eines Ubuntu-Servers, Sicherheitsupdates, SSH-Schutz und Log-Aufbewahrung.
---
Bestandsaufnahme über /etc/os-release, systemctl --failed, ss -lntu, df -h, journalctl --disk-usage und die vorhandenen UFW-, nftables- und Providerregeln. Identifiziere produktive Dienste und deren Clients. Prüfe IPv4, IPv6, Cloud-Firewall und SSH-Port. Vor Änderungen an einem bestehenden Host Sicherung, zweite SSH-Sitzung und Rettungskonsole verifizieren. Für Kubernetes Pod-, Service- und private Knotennetze zuerst mit CNI und Firewall abstimmen.

Das Tool ../../tools/host.py zeigt mit --help die Optionen. Vorschau mit dem tatsächlichen administrativen Quellnetz, dem SSH-Port und je benötigtem Dienst einer --allow-Regel erstellen. Bei öffentlich sichtbarem SSH Fail2ban erwägen, bei VPN-only Zugang zuerst Exposition bewerten. Anhand des Plattenplatzes und der Aufbewahrungsanforderungen Journal-Grenzen wählen. Für Dateilogs separate logrotate-Regeln der Dienste prüfen. Ubuntu-Sicherheitsquellen mit apt-config dump und unattended-upgrade --dry-run kontrollieren. Paket-Upgrades mit erforderlichem Neustart im Wartungsfenster durchführen.

Nach Freigabe mit --apply --console-verified auf dem Ziel ausführen. SSH erneut verbinden, Dienste extern testen, Timer kontrollieren und Wiederherstellung dokumentieren. Vorhandene überbreite Firewallregeln gesondert prüfen. Docker-Portveröffentlichung kann UFW umgehen.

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
