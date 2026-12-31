# Voice Agent Builder 1.3.3

Graphify hat auf `f5f2436` fünf neue Hinweise gemeldet. Zwei betreffen direkt das portable Voice-Profil. Drei betreffen die Engineering- und DevOps-Werkzeuge des gemeinsamen Repositorys. Die Python-Tests, die Datenbanktests und die externe Begutachtung lassen sich unabhängig nachvollziehen. [Ausgangscommit](https://github.com/dsactivi-2/DS-Scripts/commit/f5f243641f7895b2c2101045e2e3f206d56996fa) · [Graphify für diesen Commit](https://github.com/dsactivi-2/DS-Scripts/runs/163787812558)

## Neue Fälle

| Bereich | Gegenprobe |
|---|---|
| Shell-Beispiele in Skills | Der bisherige Selbsttest übersah dieselbe hostspezifische Variable unter fünf üblichen Schreibweisen. Der Test setzt die Variable nacheinander in Shell- und Konsolenblöcke einer echten Skill-Datei ein. Er prüft auch ein gültiges Konsolenbeispiel und eine Erklärung im Fließtext. |
| Rückrufdatenbank | Im bisherigen Stand verschwand bei der Migration eine zusätzliche, gleichartige UUID-Prüfung samt Betreiberkommentar. Die Testdatenbank enthält auch Installationen mit umbenannten Regeln. Die Anleitung beschreibt, wann das Upgrade eine ausdrückliche Auswahl der alten Regel braucht. [Anleitung](n8n-rueckruf.md) |
| Projektplanung und Plugin-Prüfung | Der Engineering-Assistent prüft einzeilige deutsche Texte mit geschütztem Leerzeichen sowie fehlerhafte Manifesttypen am Kommandozeileneinstieg. [Engineering-Plugin](../plugins/ds-engineering) |
| Cluster-Einrichtung | Der DevOps-Assistent prüft den absoluten kubeadm-Pfad für Vorschau und Einrichtung und verarbeitet unterstützte K3s-Beitrittsdaten. [Prüfbelege des DevOps-Plugins](pruefung-pr5.md) |

## Fortgeführte Hinweise aus früheren Reviews

Diese fünf Fälle wurden am von Graphify bewerteten `f5f2436` erneut ausgeführt.

| Diskussion | Beobachtung |
|---|---|
| [Fehlendes Manifestfeld](https://github.com/dsactivi-2/DS-Scripts/pull/9#discussion_r5105230145) | Der Inventarbefehl nennt Datei und fehlendes Feld und beendet sich mit Fehlerstatus. README und Kataloge bleiben erhalten. |
| [Fail2ban-Konfiguration](https://github.com/dsactivi-2/DS-Scripts/pull/9#discussion_r5105230161) | Bei abgelehnter Konfiguration blieb im Test der vorherige Inhalt erhalten. Der Dienststart wurde nur mit gültiger Konfiguration angefordert. Der Test verwendet ein temporäres Verzeichnis und einen simulierten Dienst. |
| [Rückruf mit UUIDv4](https://github.com/dsactivi-2/DS-Scripts/pull/9#discussion_r5105711371) | Die beiden SQL-Abfragen des ausgelieferten n8n-Workflows konnten in PostgreSQL einen v4-Auftrag anlegen, wiederholen und abrufen. Ein bereits gespeicherter v5-Auftrag war nach dem Upgrade weiterhin lesbar. |
| [Gleich aussehende Feldnamen](https://github.com/dsactivi-2/DS-Scripts/pull/9#discussion_r5105711376) | Chromium zeigte den Schlüssel `a.b` und den Pfad von `a` nach `b` in getrennten Zeilen. |
| [Zwei schnell gewählte Dateien](https://github.com/dsactivi-2/DS-Scripts/pull/9#discussion_r5106084250) | Im Browser blieb die zweite Auswahl sichtbar, auch nachdem die erste Datei verspätet fertig war. Das funktionierte auch bei einem verspäteten Lesefehler. |

## Lokal nachprüfen

Mit der [Python-Umgebung des Projekts](projektpruefung.md) im Repository ausführen. Für die PostgreSQL-Szenarien installiert npm im Ordner `tests` die im Lockfile festgelegte PostgreSQL-Laufzeit. Der Test arbeitet mit einer lokalen Datenbank und den Abfragen aus dem eingecheckten Workflow.

```sh
bash plugins/ds-wizards/scripts/check.sh
python3 -B scripts/package_voice_builder.py --check
python3 -B scripts/package_voice_builder.py --plugin-resources --check
(cd tests && npm ci --ignore-scripts --no-audit --no-fund && npm run test:callback)
```

Im gemeinsamen Stand mit [PR #5, 075d307](https://github.com/dsactivi-2/DS-Scripts/commit/075d307fdfe218b5ba318b6dce9814f22366d24c) bestanden 130 Python-Tests und zehn PostgreSQL-Szenarien. Alle 16 ZIP-Prüfsummen stimmten. Die Codex-Installation aus dem Repository und aus dem Profilarchiv lief jeweils in einem frischen Container ohne Netzwerk. In beiden Fällen bestanden der Selbsttest und der Aufruf des Vorlagen-Wizards. Der dokumentierte Mac-Kurzname wurde mit zsh und einem Profilpfad mit Leerzeichen geprüft.

SHA-256 der Profil-ZIP ist `454d1bc34e892d9da49b10b674607ccee5c748d0179d918ae81559967998a672`. [Profil herunterladen](../downloads/Codex-Voice-Agent-Builder-1.3.3.zip) · [Auf dem Mac starten](voice-builder-profil.md)
