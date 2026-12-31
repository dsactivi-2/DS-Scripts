# Issue-Tracker für das Codex-Arbeitsprofil

Übergabestand aus den zuletzt geprüften PRs. Vor der Weiterarbeit den aktuellen Commit und den Status auf GitHub abrufen.

| ID | Status | Aufgabe und letzter Beleg | Nächster Schritt und Abschlusskriterium |
|---|---|---|---|
| DS-01 | Blockiert | Bei DS-Scripts #5, Commit `a692081`, starteten die drei GitHub-Jobs wegen einer Abrechnungssperre nicht. [Lauf](https://github.com/dsactivi-2/DS-Scripts/actions/runs/52868831465) | Kontoinhaber prüft Zahlung und Actions-Budget. Danach Jobs erneut starten. Erledigt, wenn Docker, LiveKit und Workflowprüfung auf dem aktuellen PR-Stand erfolgreich gelaufen sind. |
| DS-02 | Offen | Graphify meldete in DS-Scripts #5 zwei konkrete Fehler bei Unterordnern und Leerzeilen im Vorlagenindex. Zusätzlich gab es zwei Hinweise zur Codekomplexität. [Review](https://app.graphify.com/denis-s-workspace/reviews?run=f0288af8-cb3d-46c6-8497-262cfa716628) | Bei Beauftragung beide Fälle reproduzieren, korrigieren und mit Regressionstests prüfen. Danach den neuen Review für denselben Commit auswerten. |
| DS-03 | Offen | Im Screenshot von DS-Scripts #5 waren zwölf Diskussionen und eine Freigabe offen. [PR](https://github.com/dsactivi-2/DS-Scripts/pull/5) | Aktuelle Diskussionen prüfen und erledigte Befunde zuordnen. Ein berechtigter Reviewer prüft anschließend die Freigabe. |
| HUB-01 | Erledigt | In my_workflows #5 wurden drei Befunde behoben. Sieben lokale Tests und zwei CI-Prüfungen bestanden. Graphify bestätigte drei von drei behoben und 5/5. [Commit](https://github.com/dsactivi-2/my_workflows/commit/20326b8f56542aaf040e4e9bfd380d88a6cbccfc) | Codekorrektur abgeschlossen. Der Status der GitHub-Diskussionen wird unter HUB-02 geführt. |
| HUB-02 | Zu bestätigen | GitHub verweigerte den API-Zugriff auf Review-Diskussionen mit HTTP 403. Das Schließen der drei Threads konnte nicht bestätigt werden. [PR](https://github.com/dsactivi-2/my_workflows/pull/5) | Mit berechtigtem GitHub-Zugang alle drei Threads prüfen und offene, erledigte Diskussionen schließen. Erledigt, wenn GitHub sie als aufgelöst anzeigt. |
