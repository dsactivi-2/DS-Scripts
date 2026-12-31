# Prüfbelege zu DS-Scripts PR 5

Stand der Korrekturen für DevOps 1.0.5 und Engineering 1.1.5 auf `ci/livekit-plugin`. Die externe Nachprüfung des vorherigen Auslieferungscommits `5c4cae7` meldete zwei neue Punkte. Die folgende Tabelle dokumentiert reproduzierbare lokale Belege zu diesen und den aus den vorherigen Runden fortgeführten Diskussionen. Der externe Bewertungsstand bleibt am jeweiligen Commit einsehbar. [GitHub-Lauf für 5c4cae7](https://github.com/dsactivi-2/DS-Scripts/actions/runs/52904396410) · [Graphify-Review für 5c4cae7](https://app.graphify.com/invitations/review/77d08fad-e3ef-4596-a85e-5ab7ba36edf6)

Im Stammverzeichnis die Python-3.13-Umgebung aus der [Projektprüfung](projektpruefung.md) verwenden. Der Befehl prüft den Tabellenfall mit dem angegebenen Testnamen. Erwartet wird jeweils ein bestandener Test. Die innerhalb der Tests erwarteten Ablehnungen stehen in der mittleren Spalte.

```bash
python -m unittest discover -s tests -v -k test_root_kubeadm_checks_the_canonical_executable
```

| Testname für `-k` | Prüfeingabe und erwartetes Ergebnis | Diskussion |
| --- | --- | --- |
| `test_root_kubeadm_checks_the_canonical_executable` | Bei Root-Rechten ignoriert die Suche den vom Aufrufer gesetzten PATH. Vor dem Programmstart werden Herkunft und Rechte geprüft. Die native Validierung erhält den aufgelösten absoluten Pfad. | [5106190651](https://github.com/dsactivi-2/DS-Scripts/pull/5#discussion_r5106190651) |
| `test_k3s_join_accepts_both_token_forms_without_printing_values` | Beide Beitrittsrollen akzeptieren einen nichtleeren Token oder eine Token-Datei, auch aus einem Drop-in. Ein leerer Wert und aktives cluster-init werden abgewiesen. Der Musterwert erscheint in keiner Ausgabe. | [5106190656](https://github.com/dsactivi-2/DS-Scripts/pull/5#discussion_r5106190656) |
| `test_apply_checks_every_loaded_k3s_path` | Ein reguläres geschütztes Drop-in wird geladen. Fremder Eigentümer, unerlaubte Schreibrechte, Verweise, FIFO und eine unsichere Hauptdatei beenden die Prüfung. | [5106080858](https://github.com/dsactivi-2/DS-Scripts/pull/5#discussion_r5106080858) |
| `test_plugin_validates_multiline_skill_descriptions` | UTF-8 mit und ohne Bytereihenfolgemarke, zitierte Namen und mehrzeilige Beschreibungen bestehen bei C-Locale. Ein falscher Name, doppelte Pflichtfelder und leere Beschreibung scheitern. | [5106080863](https://github.com/dsactivi-2/DS-Scripts/pull/5#discussion_r5106080863) |
| `test_k3s_binary_origin_and_exact_version` | Ein ungeschützter Binärpfad wird vor dem ersten Aufruf abgewiesen. Die exakte K3s-Release-Nummer besteht. Ein abweichender Build und eine ungültige Versionsausgabe scheitern. | [5106080871](https://github.com/dsactivi-2/DS-Scripts/pull/5#discussion_r5106080871) |
| `test_cluster_preview_validates_files_and_kubeadm_roles` | Eine fehlende oder unlesbare Konfiguration beendet die Vorschau mit Fehler. Die kubeadm-Prüfung sieht genau die angegebene Datei und weist eine unpassende Rolle sowie native Validierungsfehler zurück. | [5106080877](https://github.com/dsactivi-2/DS-Scripts/pull/5#discussion_r5106080877) |
| `test_pinned_kit_supplies_all_templates_byte_for_byte` | Identische Vorlagen sind wiederverwendbar. Abweichende Dateien und symbolische Verweise brechen die Übernahme vor dem Schreiben weiterer Dateien ab. | [5106080884](https://github.com/dsactivi-2/DS-Scripts/pull/5#discussion_r5106080884) |
| `test_only_workflows_and_actions_are_checked` | Ein registrierter Python-Dateiname mit einem Nicht-UTF-8-Byte erreicht den Linter bytegetreu, auch beim Start aus einem Unterordner. | [5106080887](https://github.com/dsactivi-2/DS-Scripts/pull/5#discussion_r5106080887) |
| `test_worker_uses_base_instructions_for_damaged_optional_role` | Jedes der drei Standardprofile hat einen simulierten Installationsfehler. Der erzeugte Worker startet, verbindet die Sitzung und begrüßt mit dem Basisprofil. | [5106080890](https://github.com/dsactivi-2/DS-Scripts/pull/5#discussion_r5106080890) |
| `test_fail2ban_validates_jail_before_service_start` | Bei einer Änderung der wirksamen Basis nach der Vorprüfung hält der letzte Test den Dienststart an. Die vorige Jail-Datei wird wiederhergestellt oder eine neue zurückgenommen. Eine fremde zwischenzeitliche Ersatzdatei bleibt erhalten. | [5106080892](https://github.com/dsactivi-2/DS-Scripts/pull/5#discussion_r5106080892) |
| `test_menu_numbers_in_json` | Die JSON-Zahl 2 erzeugt einen Workflow. Das Update mit der Zeichenfolge 3 speichert einen Dienst. Auswahl 9 wird zurückgewiesen. | [5104430123](https://github.com/dsactivi-2/DS-Scripts/pull/5#discussion_r5104430123) |
| `test_k3s_missing_binary_and_yaml_roles` | cluster-init mit Kommentar, einfachen oder doppelten Anführungszeichen oder in Großbuchstaben verhindert den Beitritt. Das gilt auch für einen wirksamen Wert aus einem Drop-in. | [5104430134](https://github.com/dsactivi-2/DS-Scripts/pull/5#discussion_r5104430134) |
| `test_k3s_missing_binary_and_yaml_roles` | Fehlt das K3s-Binary beim Anwenden, endet der Aufruf mit Fehler und einer konkreten Diagnose. | [5104430148](https://github.com/dsactivi-2/DS-Scripts/pull/5#discussion_r5104430148) |
| `test_empty_interactive_toml_path_and_directory` | Leere Pfadeingabe im Interview und Verzeichnis anstelle einer TOML-Datei führen zu einer Eingabediagnose vor dem Speichern des Profils. | [5104430167](https://github.com/dsactivi-2/DS-Scripts/pull/5#discussion_r5104430167) |
| `test_consistent_sqlite_export_and_missing_path` | Dieselbe SQLite-Datei lässt sich mit absolutem Pfad und relativ zum Startverzeichnis sichern. In beiden Sicherungen ist der erwartete Datensatz lesbar. | [5104430172](https://github.com/dsactivi-2/DS-Scripts/pull/5#discussion_r5104430172) |
| `test_worker_uses_base_instructions_for_damaged_optional_role` | Unbekannte Rollen, null und Listen führen zu einer funktionierenden Sitzung mit Produktwissen und Begrüßung. | [5104430186](https://github.com/dsactivi-2/DS-Scripts/pull/5#discussion_r5104430186) |
| `test_worker_uses_base_instructions_for_damaged_optional_role` | Fehlendes, syntaktisch fehlerhaftes und inhaltlich unvollständiges individuelles TOML erlauben den regulären Sitzungsstart und das Begrüßen. | [5104430190](https://github.com/dsactivi-2/DS-Scripts/pull/5#discussion_r5104430190) |
| `test_pinned_kit_supplies_all_templates_byte_for_byte` | Alle fünf Dateien entsprechen bytegenau dem festgelegten Git-Commit, selbst wenn in der Kit-Arbeitskopie abweichende Entwürfe liegen. | [5104430199](https://github.com/dsactivi-2/DS-Scripts/pull/5#discussion_r5104430199) |
| `test_resume_rejects_old_kit_before_changing_remote_settings` | Der alte Kit-Marker hält die Wiederaufnahme direkt nach dem Lesen des Markers an. Variablen und Branchschutz erhalten keine Schreibaufrufe. | [5104430206](https://github.com/dsactivi-2/DS-Scripts/pull/5#discussion_r5104430206) |
| `test_missing_wheel_copy_instruction_stops_build` | Fehlt die erwartete COPY-Anweisung für das mitgelieferte Wheel, wird der Build mit einer konkreten Diagnose beendet. | [5104430215](https://github.com/dsactivi-2/DS-Scripts/pull/5#discussion_r5104430215) |
| `test_only_workflows_and_actions_are_checked` | Aus Wurzel und Unterordner erhalten die nativen Prüfwerkzeuge dieselben Pfade des vollständigen Git-Index. | [5104618761](https://github.com/dsactivi-2/DS-Scripts/pull/5#discussion_r5104618761) |
| `test_only_workflows_and_actions_are_checked` | Leere sowie reine Leerraumzeilen im Vorlagenindex werden übergangen. Eine tatsächlich fehlende Vorlage wird mit ihrem Namen gemeldet. | [5104618776](https://github.com/dsactivi-2/DS-Scripts/pull/5#discussion_r5104618776) |

Zusätzlich wurde kubeadm 1.34.1 mit v1beta4-Beispielkonfigurationen geprüft. Der reguläre Aufruf `bash plugins/ds-devops/shell/cluster.sh kubeadm worker DATEI` akzeptiert eine gültige JoinConfiguration. Eine Konfiguration mit relativem CA-Pfad wird vom nativen Programm zurückgewiesen. Im isolierten Wurzeldateisystem prüft derselbe Einstieg auch Binärdateien mit unerlaubten Schreibrechten oder fremdem Eigentümer. Der anschließende Trockenlauf und die Einrichtung wurden mit einem lokalen Programm simuliert, das nur die übergebenen Argumente aufzeichnet.

Beim nativen fail2ban-Test mit Version 1.1.0 wurde die Basiskonfiguration nach dem erfolgreichen Test der Kopie geändert. Der Test am Ziel schlug fehl. Inhalt und Inode der vorherigen Datei waren danach wieder vorhanden. Für die Kit-Herkunft wurde jede Zieldatei mit `git show 94da86a4142644ce2307c4f56a0e4240912d9f18:QUELLPFAD` im Repository my_workflows verglichen. Alle fünf Dateien stimmten byteweise überein.


## Gemeinsame Engineering-Befunde aus PR 9

Die Prüfungen laufen mit demselben oben gezeigten unittest-Befehl. Die Korrektur stammt aus [Commit 128f7bd](https://github.com/dsactivi-2/DS-Scripts/commit/128f7bddce719a1c069df56407930aae02699455).

| Testname für `-k` | Prüfeingabe und erwartetes Ergebnis |
| --- | --- |
| `test_unicode_spaces_survive_init_update_and_interview` | Geschützte und schmale Leerzeichen innerhalb kopierter Texte bleiben bei Anlage, Update und Interview erhalten. |
| `test_rejects_line_breaks_and_control_characters` | Zeilenumbrüche, Tabulatoren und weitere Steuerzeichen beenden den Planungslauf mit einer Eingabediagnose. |
| `test_plugin_validates_each_manifest_before_comparing_fields` | Ungültige JSON-Formen, falsche Feldtypen und leere Pflichtwerte in jedem der beiden Manifeste werden mit Datei- oder Felddiagnose abgewiesen. Zwei gültige Manifeste werden verglichen und akzeptiert. |
