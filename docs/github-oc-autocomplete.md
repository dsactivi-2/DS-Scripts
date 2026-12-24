# GitHub `/oc` Autocomplete

**Datei:** [`userscripts/github-oc-autocomplete.user.js`](../userscripts/github-oc-autocomplete.user.js)
**Version:** 1.6.0
**Typ:** Browser-Userscript (Tampermonkey/Greasemonkey), läuft auf `https://github.com/*`

## Zweck

Erleichtert das Schreiben von OpenCode-Kommentaren auf GitHub. Statt Befehle und Trigger-Namen von Hand zu tippen, erscheint beim Tippen von `/oc`, `/ocb` oder `/oce` ein dreistufiges Auswahlmenü:

1. **Sprache:** `/oc` (Deutsch), `/ocb` (Bosnisch), `/oce` (Englisch)
2. **Kategorie:** z. B. Code & Repository, Pull Requests & Reviews, Issues & Diskussionen, Checks/Releases/Deployments, Steuerung & Zeit
3. **Trigger:** z. B. `push`, `pull_request`, `issues`, `workflow_dispatch`

Am Ende wird eine passende Frage an OpenCode in das Kommentarfeld eingefügt, z. B.:

```text
/oc ask Erkläre mir den GitHub-Actions-Trigger „push“ in einfachen Worten und wie ich ihn in einem Workflow einrichte.
```

## Installation

1. Browsererweiterung **Tampermonkey** (oder kompatible Userscript-Erweiterung) installieren.
2. `userscripts/github-oc-autocomplete.user.js` öffnen bzw. als Userscript hinzufügen (in Tampermonkey: „Neues Skript anlegen“ und Inhalt einfügen oder Datei importieren).
3. GitHub-Seite neu laden.

## Bedienung

- In ein GitHub-Kommentarfeld (Issue, PR) tippen: `/oc`, `/ocb` oder `/oce`.
- Mit `↑`/`↓` auswählen, `Enter` oder `Tab` übernehmen, `Esc` schließen.
- Nach der Sprache optional tippen, um Kategorien oder Trigger zu filtern (z. B. `/oc Issues` oder `/oc push`).
- Die Auswahl fügt den passenden `/oc ask …`-Text in das Kommentarfeld ein; absenden musst du ihn selbst.

## Was das Skript tut

- Beobachtet Kommentar-Textfelder auf GitHub.
- Zeigt ein Menü im Schatten-DOM (eigene Styles, helle/dunkle Darstellung).
- Baut die Frage je nach gewählter Sprache auf.
- Ändert nur das Textfeld im Browser; es sendet nichts automatisch ab.

## Grenzen und Risiken

- Es ist ein Komfort-Helfer; die `/oc`-Befehle wirken nur, wenn der jeweilige GitHub-Workflow sie tatsächlich verarbeitet (in `StepSales_v2` z. B. nur durch `dsactivi-2` und nicht unter fremden PRs).
- GitHub kann DOM/Textfelder ändern; dann muss der Selektor im Skript angepasst werden.
- Keine Secrets, keine Netzwerkaufrufe, `@grant none`.
- Rücknahme: Userscript in Tampermonkey deaktivieren oder löschen.

## Änderungshistorie

- **1.6.0** – aktueller Stand: dreistufiges Menü Sprache → Kategorie → GitHub-Actions-Trigger, Filter, Tastaturbedienung, helle/dunkle Darstellung.
