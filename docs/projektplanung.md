# Geführte Projektplanung · 1.1.5

Im Interview und in der JSON-Antwortdatei wählt `kind` den Projekttyp. `1` entspricht Skript, `2` Workflow und `3` Dienst. JSON akzeptiert die Menünummer als Zahl oder Text und speichert den ausgeschriebenen Typ.

Geschützte und schmale Leerzeichen bleiben innerhalb der Planungswerte erhalten, auch im Terminal-Interview. Eine Eingabe aus ausschließlich Leerzeichen gilt dort als leer.

Im Chat kannst du sagen „Plane mit engineering-init ein Projekt für meine täglichen Berichte“. Später genügt „Aktualisiere mit engineering-init-update die Planung: Die Berichte laufen jetzt auf unserem Server“. Der Agent bespricht Ziel, Alternativen, Werkzeuge und Abnahme mit dir. Das Terminal-Interview funktioniert auch allein mit Python 3.11 oder neuer unter Linux oder macOS.

Im DS-Scripts-Checkout starten. Der übergeordnete Ordner muss existieren. Der Name des neuen Projektordners ist frei wählbar.

```bash
python3 plugins/ds-engineering/tools/project_plan.py init ./mein-projekt
python3 plugins/ds-engineering/tools/project_plan.py update ./mein-projekt
```

Die Startseite README.md führt zur neuesten Revision unter planung/AKTUELL.md. Jede Revision enthält Inhaltsverzeichnis, Ablauf, Architekturentscheidung mit Begründung, Abnahmecheckliste und maschinenlesbare Antworten. Für Workflows gibt es zusätzlich eine Übergabecheckliste, für Dienste einen Betriebsplan. ISSUES.md ist ein lokaler, dauerhaft editierbarer Tracker. Vorherige Revisionen und handschriftliche Notizen bleiben erhalten. Der Update-Assistent verwendet das gespeicherte Profil. Fachliche Ergänzungen aus Freitext lassen sich im Gespräch übernehmen.

Im Interview bedeutet Enter beim Update „Wert behalten“. Vor dem Schreiben erscheint eine Vorschau. Eine JSON-Datei mit `--answers` erlaubt die Verwendung aus Automatisierungen. Als vollständiges Muster dient das erzeugte profil.json. Beim Update genügt ein JSON-Objekt mit den geänderten Feldern. Ohne `--apply` bleibt der Aufruf mit Antwortdatei eine Vorschau. Eine unveränderte Eingabe erzeugt keine neue Version.

Bei ungültigem Profil, belegtem Ziel oder konkurrierender Änderung endet das Werkzeug mit Fehlerstatus und Diagnose. Für die Rückkehr zu einer früheren fachlichen Planung deren profil.json als Antwortdatei an update übergeben. So bleibt die Historie nachvollziehbar.
