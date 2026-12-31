# Codex Voice Agent Builder · 1.2.0

Öffne dieses Profil, wenn du einen Sprachagenten planen, eine Vorlage umbauen oder Gesprächsqualität vergleichen möchtest. Codex übernimmt die Rolle des Builders. Der Ordner enthält seine Instruktionen, sechs Skills, ausführbare Werkzeuge, die modularen Vorlagen und eine lokale React-Ansicht.

## In deinem Terminal anfangen

Lade die ZIP dieser Version aus DS-Scripts herunter und entpacke sie. Auf dem Mac genügt ein Doppelklick im Finder. Wenn dein Browser bereits entpackt hat, verwende direkt den neuen Ordner. Öffne darin ein Terminal. Für den Selbsttest brauchst du Python 3.11 oder neuer. Die interaktive Unterhaltung braucht außerdem die Codex CLI und deine Anmeldung.

```bash
bash shell/voice-builder.sh selftest
bash shell/voice-builder.sh start
```

Bei der ersten Anmeldung führe `codex login` aus. Wenn Codex nach dem Projektvertrauen fragt, wähle den entpackten Builder-Ordner. Gib im Chat zum Beispiel ein:

> Nutze den Skill agent-builder. Führe mit mir das Bauinterview für eine Hotelrezeption. Frag, was beim Unterbrechen passieren soll und wie wir freie Zimmer prüfen würden. Zeige mir am Ende den Bauplan. Heute möchte ich nur den Builder testen.

Der erste Befehl prüft die mitgelieferten Dateien und einen echten Aufruf des lokalen Planers. Der zweite öffnet Codex im Profilordner, auch wenn du das Skript von einem anderen Arbeitsordner aufrufst. Die Datei `AGENTS.md` bestimmt seine Rolle. Unter `.agents/skills/` liegen seine sechs Fähigkeiten. Beende die Sitzung mit `/exit`. Mehrere Versionen lassen sich in getrennten Ordnern behalten.

## Wo du was findest

| Bestandteil | Pfad im entpackten Profil | Aufgabe |
|---|---|---|
| Instruktionen des Builders | `AGENTS.md` | Bauauftrag klären und Entscheidungen dokumentieren |
| Voice-spezifischer Planungseinstieg | `tools/voice_builder.py` | Audioarchitektur, Module, Wissensbedarf und Anbindungen auswählen |
| Profilgenerator für acht Rollen | `tools/builder.py` | Gemeinsamer Generator für einzelne Codex-Zielprofile, Versionsvergleich und Dinko-Inspektion |
| Shell-Befehle | `shell/voice-builder.sh` | Start, Selbsttest, Plan, Module, Rollen, Connectoren, Training und Wissenstest |
| Skills | `.agents/skills/` | Bauinterview, Audioarchitektur, Werkzeugverträge, Gesprächslagen, Dinko-Umbau und Gesprächstraining |
| Wissen | `knowledge/` | Fachmethoden, Memory-Auswahl und Planungsoptionen |
| Plugin | `.codex-plugin/plugin.json` | Codex-Plugin mit Anzeigenamen **Codex Voice Agent Builder** und bestehender Kennung `ds-agent-builder` |
| Austauschbare Sprachvorlage | `automation/voice_template/` | `modules.json` ordnet jede Python-Datei ihrer Aufgabe zu. Der Wizard setzt die Auswahl zusammen. |
| Prüfberichte und Werkzeugrechte | `oberflaeche/index.html` | Im Browser öffnen, Module ansehen, zwei lokale JSON-Berichte laden und geänderte Werte vergleichen |

Zum Wiederfinden auf GitHub liegen der gemeinsame Generator und der spezialisierte Voice-Einstieg auf derselben Ebene unter `plugins/ds-agent-builder/tools/`. Jede erzeugte Profilversion hat ihren eigenen Ausgabeordner. Der Generator selbst führt keine Sammlung deiner persönlichen Profile.

## Was du ausprobieren kannst

```bash
bash shell/voice-builder.sh hilfe
bash shell/voice-builder.sh module
bash shell/voice-builder.sh plan --role hotel --channel telefon --wissen dokumente --prioritaet sprechfluss --integration n8n-callback --training
bash shell/voice-builder.sh training ableiten fixtures/gespraechstraining/lernset.json
bash shell/voice-builder.sh wizard --help
bash shell/voice-builder.sh wissenstest pilot --satz A
```

Der Planer gibt seine Entscheidungen im Terminal aus. Für eine Beratung, einen Verkauf oder eine Umfrage lassen sich Rolle, Wissen, Anrede, Stimme und Werkzeuge unabhängig planen. Die LiveKit-Kaskade ist als Vorlage vorhanden. Native Realtime-Varianten mit GPT oder Gemini sind Vergleichskandidaten. Die Qualität entscheidet sich im Hörtest mit deinem Kanal, deiner Sprache und deinem Testkonto.

Mit `wissen-nachschlagen` verwenden das generierte Textprofil und die Sprachvorlage dieselbe lokale Suchfunktion. Sie liefert zum Beispiel zur Frage nach dem Frühstück einen Absatz und seine Quelldatei. Beim Import eines bestehenden Fachprofils meldet der Voice-Wizard ausdrücklich angefragte Werkzeuge, für die ihm eine passende Sprachfunktion fehlt. `n8n-callback` ist die gezielte Anbindung für einen bestätigten Rückruf.

Für die Browseransicht kannst du auch `bash shell/voice-builder.sh ansicht` ausführen und die angezeigte lokale Adresse öffnen. Wähle **Module**, **Anbindungen** oder **Prüfberichte**. Der Vergleich liest die ausgewählten Berichte im Browser. Strg+C beendet die Ansicht.

## Nach einem Gespräch weiterarbeiten

1. Freigegebene, minimierte Ausschnitte mit der betroffenen Stelle und einer fachlich erwarteten Reaktion vorbereiten. Synthetische Beispiele sind mitgeliefert.
2. Mit dem Trainingstool eine Übung für Mitarbeitende und einen Regressionstest für den Voice-Agenten ableiten. Eine Regression liegt vor, wenn ein zuvor erfolgreicher Fall nach einer Änderung schlechter wird.
3. Ein Modul ändern. Bisherige und neue Version an denselben zurückgehaltenen Fällen bewerten. Erhobene Audiozeiten und Hörurteile separat erfassen.
4. Im lokalen Berichtsvergleich die geänderten Ergebnisse prüfen. Für eine Veröffentlichung die fachliche und akustische Abnahme sowie die Testanbindung belegen.

Die weiteren Anleitungen liegen im Paket unter `docs/`, darunter `gespraechstraining.md`, `n8n-rueckruf.md`, `wissenstest.md`, `agent-wizard.md` und `ecc-im-voice-builder.md`.

Du kannst auch direkt mit gewöhnlichen Sprecherzeilen starten. `training vorbereiten` vergibt Zugnummern. Im Gespräch mit dem Builder prüfst du die vorgeschlagene Stelle und legst fest, wie eine gute Antwort erkennbar wäre. Das Beispiel kommt ohne eigene Kundendaten aus.

```bash
bash shell/voice-builder.sh training vorbereiten fixtures/gespraechstraining/sprecherzeilen.txt --ursprung rollenspiel-termin-a --herkunft synthetisch --freigegeben --datenminimiert
```

## Optional als Plugin in weiteren Codex-Projekten

Der Einstieg über `start` arbeitet mit projektlokalen Skills. Möchtest du dieselben Fähigkeiten auch aus anderen Arbeitsordnern aufrufen, registriere das mitgelieferte Plugin einmal aus dem entpackten Ordner. Verwende eine Codex-Version mit `codex plugin add`.

```bash
codex plugin marketplace add .
codex plugin add ds-agent-builder@ds-voice-builder-local
codex plugin list --json
```

Starte anschließend eine neue Codex-Sitzung. Im Eintrag **Codex Voice Agent Builder** findest du die Skills. Die AGENTS.md als Standardrolle erhältst du beim Start im Profilordner. Eine optionale Plugin-Installation kannst du mit `codex plugin remove ds-agent-builder@ds-voice-builder-local` zurücknehmen.

## Archiv neu erzeugen

Für die Pflege im DS-Scripts-Checkout erzeugt `python3 scripts/package_voice_builder.py` das Archiv aus dem Git-Inventar und den dazugehörigen Dateien des Arbeitsbaums. `--check` vergleicht den Neubau byteweise mit der ausgelieferten ZIP. Neue Inhalte bekommen eine neue Version. Die Prüfsumme jeder veröffentlichten ZIP steht in `downloads/SHA256SUMS`. Zur Pflege der optionalen Browseransicht im Ordner `plugins/ds-agent-builder/oberflaeche` mit `npm ci --ignore-scripts` und `npm run build` das lokale Bundle bauen. Das fertige Paket enthält die Browseranwendung für den Offlinebetrieb.

Der Git-Katalog kopiert beim Installieren nur den Plugin-Ordner in den Codex-Cache. Dafür erzeugt derselbe Paketbefehl mit `--plugin-resources` ein eigenes Vorlagenarchiv. Die Shell öffnet über `tools/template_source.py` die passenden Dateien aus Checkout, Profil oder Plugin-Cache. Mit `--plugin-resources --check` prüft die Projektprüfung die Identität dieser Vorlagen.
