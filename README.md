# DS-Scripts

Zentrale, versionierte Sammlung für Denis’ Skripte und Userscripts – an einem Ort, auf GitHub gesichert und mit Dokumentation.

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

## Einen Agenten im Checkout planen

Starte `codex` im Ordner DS-Scripts. Mit „Nutze $builder-einstieg und plane mit mir die Telefonannahme einer Hotelrezeption“ beginnst du das Bauinterview. Das Ergebnis ist ein Plan im Chat. Wenn das Plugin `ds-agent-builder` installiert ist, nutzt der Einstieg dessen Bauinterview. Ein Profil entsteht bei einem eigenen Bauauftrag mit Zielordner.

## Enthaltene Skripte

| Skript | Datei | Doku |
| --- | --- | --- |
| GitHub `/oc` Autocomplete | [`userscripts/github-oc-autocomplete.user.js`](userscripts/github-oc-autocomplete.user.js) | [`docs/github-oc-autocomplete.md`](docs/github-oc-autocomplete.md) |
| Verwaltungsmenü | [wizard.py](automation/wizard.py) | [Einstieg](docs/wizard.md) |
| GitHub-Repo-Wizard | [repo_wizard.py](automation/repo_wizard.py) | [Repo-Wizard](docs/repo-wizard.md) |
| LiveKit-Agenten-Wizard | [agent_wizard.py](automation/agent_wizard.py) | [Agenten-Wizard](docs/agent-wizard.md) |

## Neues Skript aufnehmen

1. Passenden Unterordner wählen (z. B. `userscripts/`, später z. B. `shell/`, `python/`, `automation/`).
2. Skript mit sprechendem Namen ablegen; keine Secrets oder persönlichen Daten hineinschreiben.
3. Dokumentation unter `docs/<skriptname>.md` anlegen und in der Tabelle oben verlinken.
4. Syntax/Test ausführen und Ergebnis notieren.
5. Commit mit Conventional Commit (`feat:`, `fix:`, `docs:`, `chore:`) und Push nach `main`.

## Downloads und Übergabe

[ZIP-Pakete und Prüfsummen](https://github.com/dsactivi-2/DS-Scripts/tree/main/downloads) · [Projektstand und offene Betriebsprüfungen](docs/wizard-status.md)
