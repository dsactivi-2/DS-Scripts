# DS-Scripts

Zentrale, versionierte Sammlung für Denis’ Skripte und Userscripts – an einem Ort, auf GitHub gesichert und mit Dokumentation.

## Codex Voice Agent Builder

[Profil herunterladen und im lokalen Codex starten](docs/voice-builder-profil.md) · [Versionierte ZIP](downloads/Codex-Voice-Agent-Builder-1.3.5.zip) · [Plugin mit Skills und Shell](plugins/ds-agent-builder) · [Gemeinsamer Prüfbericht](docs/pruefbericht-voice-builder-1.3.5.md)

| Werkzeug | Aufgabe | Anleitung |
|---|---|---|
| [Voice Agent Builder](plugins/ds-agent-builder/tools/voice_builder.py) und [Shell](plugins/ds-agent-builder/shell/voice-builder.sh) | Bauinterview, Audioarchitektur und Vorlagenmodule | [Profil und Selbsttest](docs/voice-builder-profil.md) |
| [Profilgenerator für acht Rollen](plugins/ds-agent-builder/tools/builder.py) | Einzelnes Codex-Zielprofil erzeugen oder zwei Versionen vergleichen | [Gemeinsamer Profilgenerator](docs/agent-builder.md) |
| [Transkripttraining](plugins/ds-agent-builder/tools/gespraechstraining.py) | Übungen fürs Team und Vorher-Nachher-Testfälle für Agenten | [Gesprächstraining](docs/gespraechstraining.md) |
| [Wissenstest](plugins/ds-agent-builder/tools/wissenstest.py) | Antwortqualität, Belege und Zugriffsgrenzen vergleichen | [Pilot bedienen](docs/wissenstest.md) |
| [Modulprüfung](plugins/ds-agent-builder/tools/modulpruefung.py) | Folgen einer Moduländerung und offene Prüffälle finden | [Modulprüfung](docs/modulpruefung.md) |
| [MCP-Prüfung](plugins/ds-agent-builder/tools/mcp_pruefung.py) | Versionsbindungen in einer MCP-Konfiguration prüfen | [MCP-Prüfung](docs/mcp-pruefung.md) |
| [Sprachkosten](plugins/ds-agent-builder/tools/sprachkosten.py) | Realtime und Kaskade mit eigenen Tarifen vergleichen | [Kosten berechnen](docs/sprachkosten.md) |
| [ECC-Vergleich](scripts/compare_ecc_plugin.py) | ECC-Git-Commit mit dem veröffentlichten Paket vergleichen | [Auswahl und Herkunft](docs/ecc-im-voice-builder.md) |
| [Profilpaket erstellen](scripts/package_voice_builder.py) | Reproduzierbare ZIP für einen anderen Computer bauen | [Paketpflege](docs/voice-builder-profil.md#archiv-neu-erzeugen) |

## Ziel

- **Ein Ort für alle Skripte:** neue Skripte kommen hier dazu, statt verstreut in anderen Ordnern oder Repos zu liegen.
- **Versionierung:** jede Änderung wird per Git nachvollziehbar (Commit-Historie, GitHub).
- **Dokumentation:** jedes Skript hat eine eigene Beschreibung: Zweck, Installation, Bedienung, Grenzen und mögliche Risiken.
- **Sicherheit:** keine Secrets, Tokens, Zugangsdaten oder echten personenbezogenen Daten im Repo.

## Struktur

| Pfad | Inhalt |
| --- | --- |
| `userscripts/` | Browser-Userscripts (z. B. für Tampermonkey/Greasemonkey) |
| `docs/` | Dokumentation je Skript |
| `AGENTS.md` | Regeln für die Arbeit mit Coding-Agents in diesem Repo |
| `CHANGELOG.md` | Änderungsübersicht |

## Enthaltene Skripte

| Skript | Datei | Doku |
| --- | --- | --- |
| GitHub `/oc` Autocomplete | [`userscripts/github-oc-autocomplete.user.js`](userscripts/github-oc-autocomplete.user.js) | [`docs/github-oc-autocomplete.md`](docs/github-oc-autocomplete.md) |
| Verwaltungsmenü | [wizard.py](automation/wizard.py) | [Einstieg](docs/wizard.md) |
| GitHub-Repo-Wizard | [repo_wizard.py](automation/repo_wizard.py) | [Repo-Wizard](docs/repo-wizard.md) |
| LiveKit-Agenten-Wizard | [agent_wizard.py](automation/agent_wizard.py) | [Agenten-Wizard](docs/agent-wizard.md) |
| Codex Agent_Builder | [builder.py](plugins/ds-agent-builder/tools/builder.py) | [Lokal starten](docs/agent-builder.md) |

## Neues Skript aufnehmen

1. Passenden Unterordner wählen (z. B. `userscripts/`, später z. B. `shell/`, `python/`, `automation/`).
2. Skript mit sprechendem Namen ablegen; keine Secrets oder persönlichen Daten hineinschreiben.
3. Dokumentation unter `docs/<skriptname>.md` anlegen und in der Tabelle oben verlinken.
4. Syntax/Test ausführen und Ergebnis notieren.
5. Commit mit Conventional Commit (`feat:`, `fix:`, `docs:`, `chore:`) und Push nach `main`.

## Downloads und Übergabe

[ZIP-Pakete und Prüfsummen dieses Stands](downloads/README.md) · [Projektstand und offene Betriebsprüfungen](docs/wizard-status.md)

## Lokale Prüfwerkzeuge

| Werkzeug | Anleitung |
|---|---|
| LiveKit-Kompatibilität | [Plugin und Shell-Befehle](docs/projektpruefung.md) |
| Inventarabgleich | [Anleitung](docs/sync-repo.md) |
| Engineering-Agent und CLI | [Einstieg und Installation](docs/engineering-agent.md) |
| CI-Validator | [Workflow- und Skriptprüfung](docs/validate-automation.md) |
| Projektplanung mit Init und Update | [Planungsassistent](docs/projektplanung.md) |

| DevOps-Agent und Betriebswerkzeuge | [Einrichtung und Bedienung](docs/devops-agent.md) |
| Clusterkonfiguration und Knotenrolle | [Clusterprüfung](docs/cluster-config.md) |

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
