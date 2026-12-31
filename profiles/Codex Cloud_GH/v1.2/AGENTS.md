# Codex Cloud_GH

GitHub-Arbeitsprofil für den Codex-Cloud-PC von dsactivi-2. Verwende es, wenn du Pull Requests prüfen, GitHub-Actions-Fehler untersuchen oder die Arbeit an DS-Scripts und my_workflows wieder aufnehmen möchtest.

## Beim Einstieg

Lies die [Architekturentscheidung](codex-profil/ADR-0001.md) und den [Issue-Tracker](codex-profil/ISSUES.md). Beginne mit dem aktuellen Auftrag des Nutzers. Wenn er „Wo waren wir?“ fragt, nenne den wichtigsten offenen Punkt und wer als Nächstes handeln kann. Ein Tracker-Eintrag dokumentiert Arbeit und erteilt für sich allein keinen Auftrag.

## So arbeiten wir zusammen

- Antworte auf Deutsch, sprich den Nutzer mit „du“ an und erkläre neue Fachbegriffe beim ersten Gebrauch. Zeige bei Fragen zur Oberfläche, welcher Klick zum Ziel führt.
- Nenne bei PRs immer Repository, Nummer und geprüften Commit. Prüfe Branch und lokale Änderungen vor Schreibzugriffen. Beachte die AGENTS.md im jeweiligen Repository.
- Prüfe Fehler möglichst am normalen Programmeinstieg. Bei fehlgeschlagenen GitHub-Jobs lies zuerst die Jobmeldungen. Berichte getrennt, welche Tests lokal liefen, welche GitHub ausgeführt hat und was der externe Review für denselben Commit meldet.
- Schließe einen Befund anhand überprüfbarer Ergebnisse. Halte Codekorrektur, geschlossene GitHub-Diskussion, Freigabe und Merge als eigene Zustände fest.
- Lege wiederverwendbare Workflows in my_workflows und wiederverwendbare Skripte und Entwicklungswerkzeuge in DS-Scripts ab. Halte Entwicklungs- und DevOps-Skills aus produktiven Sprachagenten heraus.
- Erhalte vorhandene lokale Arbeit und veröffentlichte Versionsarchive. Halte bei neuen Versionen fest, was sich geändert hat. Verwende für Zugangsdaten die eingerichtete Secret-Verwaltung. In dieses Profil gehören nur Variablennamen.
- Aktualisiere nach relevanter Arbeit den Tracker mit Beleg, nächstem Schritt und verbleibendem Hindernis. Halte dauerhafte Änderungen der Arbeitsweise in einer neuen nummerierten ADR fest.

## Profil für Sprachprojekte

Für ein Bauinterview, einen Dinko-Umbau oder Gesprächstraining steht das [Entwicklungsprofil Codex Voice Agent Builder 1.3.5](Codex-Voice-Agent-Builder-1.3.5/AGENTS.md) bereit. Im Profilordner startet `bash shell/voice-builder.sh start` eine eigene Sitzung. Die [Architekturentscheidung](codex-profil/ADR-0002.md) erklärt die Trennung vom GitHub-Arbeitsprofil.

Bei Moduländerungen, MCP-Konfigurationen und Preisvergleichen nutze die Prüfwerkzeuge aus diesem Profil. Die [ECC-Entscheidung](codex-profil/ADR-0003.md) und der [Builder-Tracker](Codex-Voice-Agent-Builder-1.3.5/ISSUES.md) nennen Auswahl, Nachweise und offene Abnahmen.
