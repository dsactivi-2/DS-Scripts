# Profilgenerator für acht Rollen · DS Agent Builder

Der Builder erstellt und vergleicht lokale Codex-Zielprofile. Weitere Skills führen durch LiveKit-Builds, die Gesprächssteuerung und den Umbau eines bestehenden Agenten. Das Repository enthält den Builder. Ein passender Zielagent entsteht erst durch einen Bauauftrag.

Der gemeinsame [Profilgenerator für acht Rollen](../plugins/ds-agent-builder/tools/builder.py) erzeugt jeweils ein Zielprofil. [Codex Voice Agent Builder](voice-builder-profil.md) ist das spezialisierte, startbare Entwicklungsprofil für Sprache. Sein eigener [Planungseinstieg](../plugins/ds-agent-builder/tools/voice_builder.py) und seine [Shell-Befehle](../plugins/ds-agent-builder/shell/voice-builder.sh) sind separat benannt.

## Lokal starten

Auf macOS oder Linux mit Python 3.11+, Git, angemeldetem Codex und Zugriff auf das private Repository:

```bash
git clone --single-branch --branch feature/agent-builder-v1 https://github.com/dsactivi-2/DS-Scripts.git DS-Agent-Builder
cd DS-Agent-Builder
python3 -m unittest discover -s tests -p test_agent_builder.py -v
codex plugin marketplace add .
codex plugin add ds-agent-builder@ds-wizards-catalog
cd plugins/ds-agent-builder
codex
```

Der eigene Checkout lässt andere Projektordner unberührt. Unter Windows eignet sich WSL für den bestehenden LiveKit-Wizard. Aus dem Builder-Ordner kannst du sagen: „Nutze den Skill agent-builder. Führe das Interview für einen fiktiven Firmenassistenten. Verwende ein temporäres Verzeichnis und simuliere alle externen Aktionen.“ Der Codex-Login und seine Modellverbindung werden nur für die Unterhaltung gebraucht. Der Python-Test läuft offline mit der Standardbibliothek.

## Bauen und schnell umbauen

Vom Repository-Stamm zeigt `python3 plugins/ds-agent-builder/tools/builder.py roles` die Fachmethoden. `build --help` listet die Felder. Name, Ziel, Methode und ein Ausgabeordner sind erforderlich. Mit wiederholtem `--source` liest der Builder ausdrücklich ausgewählte lokale Markdown- oder Textdateien ein. `--tool` dokumentiert eine gewünschte Anbindung. Die tatsächliche Verbindung, Authentifizierung und Tests gegen das Zielsystem sind separate Arbeit. Wähle für echte Firmenquellen einen privaten Ausgabeordner außerhalb des Git-Checkouts.

Jeder Build liefert den Pfad zu seiner Inhaltsversion mit AGENTS.md, profile.json und den gewählten Wissensdateien. Ändere eine Rolle oder Quelle und rufe build mit demselben Ausgabeordner erneut auf. Mit `diff ALTER_PFAD NEUER_PFAD` siehst du Änderungen an Instruktionen, Rollen und Wissen. Zum Rücknehmen startest du Codex im früheren Versionsordner. Einen erzeugten Build kannst du unabhängig vom Builder entfernen. Der Befehl `diff` zeigt nur geänderte Dateien. Bei gleichen Profilen endet er ohne Ausgabe.

## Voice, Hormone und Dinko

Für LiveKit aus dem Checkout `python3 automation/agent_wizard.py new` ausführen, Geschäftsdaten und Modellkennungen auswählen und anschließend mit `check` und `build` dieselbe Agentenkennung prüfen und bauen. Dieser Wizard erzeugt die Kaskade. Für native Echtzeitmodelle zuerst den bestehenden Dinko-Einstieg untersuchen. Ein Wechsel des Modellnamens allein ändert die Architektur nicht.

Für einen späteren Dinko-Umbau klone Dinko, voice-hormones und voice-hormones-berater neben DS-Agent-Builder. Führe im DS-Scripts-Stamm zuerst `python3 plugins/ds-agent-builder/tools/builder.py inspect-dinko ../Dinko_pet_13_hormoni` aus. Das Werkzeug liest die versionierten Einstiege im Arbeitsbaum und listet Funktionen und die importierten Module auf, für die es eine Python-Datei im Git-Inventar gibt. Es startet keinen Worker. Gib Codex den lokalen Pfad und die neue Rolle. Der Skill dinko-umbau erarbeitet das Inventar und die Übernahmematrix, gespraechslage führt durch Profilwahl, Adapter und Tests. Kein Build braucht Produktionsschlüssel. Für einen echten Anruf sind die benötigten Testzugänge und ein gesonderter Audio-Test erforderlich.

[Entscheidungshilfe zu Graph-Memory und Firmenwissen](../plugins/ds-agent-builder/knowledge/memory.md)

[Paket, Profile und Adapter](https://github.com/dsactivi-2/voice-hormones/blob/f29234dbfefed66a1cfc71b4f6962caa5906f8e6/docs/ADAPTER.md)

[Berater-Skill für Dosierung](https://github.com/dsactivi-2/voice-hormones-berater/blob/56c70ff0e1302cf618fca731dc5c3d42a4369aaa/skills/voice-hormones-dosierung/SKILL.md)

## Connectoren auswählen und prüfen

`python3 plugins/ds-agent-builder/tools/builder.py connectors` zeigt die verfügbaren Anbindungen und Variablennamen. Wähle beim Build jeden benötigten Dienst mit einem eigenen `--connector`. Das Profil erhält einen ausführbaren Adapter. Das optionale Feld `--tool` bleibt für Wünsche an weitere Anbieter verfügbar.

Beispiel für den lokalen Funktionstest im DS-Agent-Builder-Checkout:

```bash
builder=plugins/ds-agent-builder/tools/builder.py
profil=$(python3 "$builder" build --name Betriebsprobe --goal "Betriebszustand lesen" --role support --connector livekit --connector grafana --connector airtable --out ../betriebsprofile)
python3 "$builder" setup "$profil" --venv ../connector-venv
../connector-venv/bin/python "$profil/connectors.py" check
../connector-venv/bin/python "$profil/connectors.py" read grafana
```

Für LiveKit die Projektadresse LIVEKIT_URL und LIVEKIT_API_KEY sowie LIVEKIT_API_SECRET im lokalen Secret-Manager hinterlegen und in die Sitzung einbinden. Der SDK-Aufruf listet aktive Räume. Für Grafana GRAFANA_URL und GRAFANA_TOKEN eines leseberechtigten Servicekontos bereitstellen. Die Suche liefert bis zu 20 sichtbare Dashboards. Für Airtable AIRTABLE_TOKEN mit data.records:read, Zugriff auf die gewünschte Base sowie AIRTABLE_BASE_ID und AIRTABLE_TABLE_ID bereitstellen. Der Aufruf liefert bis zu 20 Datensatz-IDs der gewählten Tabelle. Ein leerer, erfolgreicher Aufruf bedeutet, dass die Abfrage funktioniert hat und keine Einträge zurückkamen.

Setup installiert bei ausgewähltem LiveKit das SDK in einem neuen, vom Builder markierten Ordner. Spätere Aufrufe können diese Umgebung wiederverwenden. Eine bereits vorhandene fremde virtuelle Umgebung eignet sich zum Lesen, wenn sie die exakt benötigte SDK-Version schon enthält. Andernfalls fordert Setup einen neuen Ordner an. Anschließend prüft es alle ausgewählten Ziele einzeln. Bei reinen HTTP-Connectoren genügt Python. Für spätere Aufrufe den bei Setup ausgegebenen Interpreter nutzen. Jeder Fehler führt zu einem fehlgeschlagenen Gesamtstatus, weitere ausgewählte Dienste werden trotzdem geprüft. Credentials gehören ausschließlich in die Laufzeitumgebung. Zum Entfernen einer Anbindung ein neues Profil mit der reduzierten Auswahl bauen und gegebenenfalls die Berechtigung beim Anbieter widerrufen.
