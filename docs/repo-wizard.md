# Repo-Wizard · Version 1

Start mit Python 3.11+, Git und GitHub CLI: `python3 automation/wizard.py`.
Der Login erfolgt im GitHub-Browserdialog. Der Benutzer braucht Repository-Erstellung,
Workflow-Schreibrechte, Zugriff auf my_workflows und Administrationsrechte für Rulesets.
Der GitHub-Tarif muss Branch-Rulesets für private Repositorys unterstützen.

## Bedienung

Vorschau: `python3 automation/repo_wizard.py --repo OWNER/NAME --test 'bash ci/test.sh'`.
Mit `--source /pfad/zum/projekt` übernimmt der Wizard den committierten Stand samt
erreichbarer Git-Historie. Diese wird in das neue private Repo übertragen; vorab auf
vertrauliche Inhalte prüfen. Ohne Quelle enthält der erste Commit die CI-Einrichtung.
Der angegebene Testbefehl muss zum Projekt passen, alle benötigten Pakete installieren
und bei einem Fehler einen Fehlerstatus liefern. Ohne Projektcode können die Tests rot sein.

Zum Erstellen `--apply` ergänzen. Das Menü bietet beide Modi an. Der Wizard verwendet
einen festen Vorlagencommit aus my_workflows. Er erstellt ein privates Repo, pusht
main, setzt PR_FAILURE_POLICY und installiert das aktive Ruleset mit Pflichtcheck,
PR-Pflicht, aufgelösten Diskussionen sowie Schutz vor Force-Push und Löschen.
Null vorgeschriebene Zweitfreigaben ermöglichen Einzelarbeit.

## PR-Fehler

Ein neuer Commit startet die Tests erneut. Für Formatkorrekturen optional
`gh secret set PR_REPAIR_TOKEN --repo OWNER/NAME` verwenden und ein auf dieses
Repo beschränktes Token mit Contents-Schreibrecht im geschützten Dialog eingeben.
Der Bot formatiert nur geänderte Python-Dateien außerhalb von .github in eigenen
Branches (höchstens 100 geänderte Dateien, maximal 500 KB pro Datei). Fremde Forks
werden ausgelassen. Der normale Actions-Token dient zum einmaligen Neustart und
Kommentieren. Bei erneutem Fehler schließt repair-close den PR, repair-open lässt
ihn offen. Allgemeine Logikfehler und inhaltliche Mergekonflikte erfordern ein Review.
Ein bereits geschlossener PR kann in GitHub wieder geöffnet werden.

## Diagnose und Rücknahme

Meldungen stehen im Terminal und als Ereignisse in ~/.ds-wizard/events.jsonl
(DS_WIZARD_LOG_DIR überschreibt den Logordner). Externe CLI-Diagnosen bleiben im Terminal.
Nach dem ersten Push mit `--repo OWNER/NAME --resume --apply --policy repair-close`
fortsetzen. Das Git-Bundle unter ~/.ds-wizard/state/OWNER/NAME sichert den initialen
Commit. Bei einem Fehler während der Repo-Erstellung den GitHub-Zustand prüfen;
ein bereits existierendes fremdes Repo wird nicht übernommen. Bei Konflikten mit
bestehenden Vorlagendateien bricht die Einrichtung vor der Repo-Erstellung ab.
Zur Rücknahme das erzeugte Ruleset und die zwei Workflows gezielt deaktivieren.
Repository-Löschung ist eine gesonderte manuelle Entscheidung.

## Agentenlabels · AP 02

Mit Python 3.11+, GitHub CLI und Zugriff auf das Zielrepo lässt sich der Stand aus dem versionierten Hub übernehmen.

```bash
python3 automation/repo_wizard.py --repo OWNER/REPO --labels-only
python3 automation/repo_wizard.py --repo OWNER/REPO --labels-only --apply
```

Die erste Variante zeigt die Änderungen. Die zweite erstellt fehlende Labels und gleicht Farbe und Beschreibung der verwalteten Labels ab. Fremde Labels und Issue-Zuordnungen bleiben bestehen. Bei Neueinrichtung optional --with-labels ergänzen. Der Schalter aktiviert keinen Dispatcher. Vorherige Farben und Beschreibungen bei Bedarf vorab sichern und über die Label-Verwaltung zurücksetzen. Details im [Pilotbetrieb](agent-runner.md).
